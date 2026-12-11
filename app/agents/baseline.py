import os
from typing import Any

import httpx
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.github_agent import _content_to_text, _required_env
from app.agents.prompts import SPECIALIST_SYSTEM_PROMPT
from app.services.token_metrics import aggregate_message_usage


async def ask_without_tools(question: str, repository: str | None = None) -> dict[str, Any]:
    """Carrega issues abertas no prompt e executa uma única chamada Gemini, sem tools."""
    token = _required_env("GITHUB_TOKEN")
    api_key = _required_env("GOOGLE_API_KEY")
    model_name = _required_env("GEMINI_MODEL")
    target_repo = repository or os.getenv("GITHUB_REPO", "")
    if not target_repo or "/" not in target_repo:
        raise RuntimeError("Informe o repositório no formato owner/name.")

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    issues: list[dict[str, Any]] = []
    truncated = False

    async with httpx.AsyncClient(timeout=30) as client:
        for page in range(1, 4):
            response = await client.get(
                f"https://api.github.com/repos/{target_repo}/issues",
                headers=headers,
                params={"state": "open", "per_page": 100, "page": page},
            )
            if response.status_code >= 400:
                raise RuntimeError(
                    f"Falha ao carregar issues do GitHub ({response.status_code}): {response.text[:500]}"
                )
            batch = response.json()
            page_issues = [
                {
                    "number": item.get("number"),
                    "title": item.get("title"),
                    "state": item.get("state"),
                    "labels": [label.get("name") for label in item.get("labels", [])],
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "html_url": item.get("html_url"),
                    "body": (item.get("body") or "")[:6000],
                }
                for item in batch
                if "pull_request" not in item
            ]
            issues.extend(page_issues)
            if len(batch) < 100:
                break
            if page == 3:
                truncated = True

    if not issues:
        issue_context = "Nenhuma issue aberta foi encontrada."
    else:
        issue_context = __import__("json").dumps(issues, ensure_ascii=False)

    prompt = (
        f"{SPECIALIST_SYSTEM_PROMPT}\n\n"
        f"REPOSITÓRIO: {target_repo}\n"
        f"ISSUES ABERTAS (dados carregados pela aplicação; não há ferramentas disponíveis):\n"
        f"{issue_context}\n\n"
        f"SOLICITAÇÃO: {question}\n"
        "Analise somente os dados fornecidos. Não afirme que consultou o GitHub por ferramentas. "
        "Diferencie fatos de inferências e informe se o conjunto foi limitado."
    )
    model = ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key, temperature=0)
    response = await model.ainvoke(prompt)
    usage = aggregate_message_usage([response])
    if usage:
        usage["model_calls"] = 1

    return {
        "answer": _content_to_text(response.content),
        "usage": usage,
        "tools_available": [],
        "tool_calls": [],
        "specialist": "Baseline sem Function Calling",
        "provider": "Google Gemini",
        "model": model_name,
        "mode": "without_tools",
        "issues_loaded": len(issues),
        "issues_truncated": truncated,
        "context_characters": len(issue_context),
    }
