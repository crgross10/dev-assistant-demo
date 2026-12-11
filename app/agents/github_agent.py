import os
from typing import Any

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient

from app.agents.prompts import SYSTEM_PROMPT


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Configure {name} no arquivo .env.")
    return value


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(part for part in parts if part)
    return str(content)


def _usage_from_messages(messages: list[Any]) -> dict[str, Any]:
    # Normalizado pelo LangChain quando o provedor fornece usage_metadata.
    for message in reversed(messages):
        usage = getattr(message, "usage_metadata", None)
        if usage:
            return dict(usage)
        metadata = getattr(message, "response_metadata", None) or {}
        usage = metadata.get("usage_metadata") or metadata.get("token_usage")
        if usage:
            return dict(usage)
    return {}


async def ask_agent(question: str, repository: str | None = None):
    github_token = _required_env("GITHUB_TOKEN")
    google_api_key = _required_env("GOOGLE_API_KEY")
    model_name = _required_env("GEMINI_MODEL")

    mcp = MultiServerMCPClient({
        "github": {
            "transport": "http",
            "url": "https://api.githubcopilot.com/mcp/",
            "headers": {
                "Authorization": f"Bearer {github_token}",
                "X-MCP-Toolsets": "issues,pull_requests,repos",
                "X-MCP-Readonly": "true",
            },
        }
    })
    tools = await mcp.get_tools()
    if not tools:
        raise RuntimeError("GitHub MCP não retornou ferramentas; verifique token e permissões.")

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=google_api_key,
        temperature=0,
    )
    agent = create_agent(llm, tools, system_prompt=SYSTEM_PROMPT)

    target_repo = repository or os.getenv("GITHUB_REPO", "")
    prompt = question
    if target_repo:
        prompt += f" Restrinja a análise ao repositório {target_repo}."
    prompt += " Apenas consulte dados; não faça alterações."

    state = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
    messages = state.get("messages", [])
    final_message = messages[-1] if messages else None
    return {
        "answer": _content_to_text(getattr(final_message, "content", "")),
        "usage": _usage_from_messages(messages),
        "tools_available": [tool.name for tool in tools],
        "provider": "Google Gemini",
        "model": model_name,
    }
