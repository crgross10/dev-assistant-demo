from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agents.github_agent import ask_agent
from app.services.token_metrics import normalize_usage

router = APIRouter()

class AskRequest(BaseModel):
    question: str = Field(min_length=3)
    repository: str | None = None

@router.post("/ask")
async def ask(payload: AskRequest):
    try:
        result = await ask_agent(payload.question, payload.repository)
        result["usage"] = normalize_usage(result.get("usage"))
        return result
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
