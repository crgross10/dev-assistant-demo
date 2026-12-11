from fastapi import APIRouter, HTTPException
from httpx import HTTPError
from pydantic import BaseModel, Field

from app.agents.baseline import ask_without_tools
from app.agents.github_agent import ask_agent
from app.services.token_metrics import normalize_usage

router = APIRouter()


class AskRequest(BaseModel):
    question: str = Field(min_length=3)
    repository: str | None = None


class CompareRequest(BaseModel):
    question: str = Field(min_length=3)
    repository: str | None = None


def _normalize_result(result: dict):
    result["usage"] = normalize_usage(result.get("usage"))
    return result


@router.post("/ask")
async def ask(payload: AskRequest):
    try:
        return _normalize_result(await ask_agent(payload.question, payload.repository))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Falha de comunicação: {exc}") from exc


@router.post("/compare")
async def compare(payload: CompareRequest):
    """Executa baseline sem tools e agente com GitHub MCP para comparação."""
    try:
        baseline = await ask_without_tools(payload.question, payload.repository)
        agent = await ask_agent(payload.question, payload.repository)
        return {
            "baseline": _normalize_result(baseline),
            "agent": _normalize_result(agent),
            "comparison_note": (
                "Baseline injeta até 300 issues abertas no prompt; o agente consulta o GitHub "
                "via MCP conforme a decisão do modelo. As estratégias de recuperação diferem."
            ),
        }
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
