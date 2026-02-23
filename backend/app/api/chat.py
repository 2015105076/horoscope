import json
from typing import Iterable, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..core.llm_client import LLMClient
from ..core.prompts import SYSTEM_PROMPT, build_user_prompt
from ..core.safety import build_meta, classify_risk, extra_disclaimer

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    topic: str = "general"
    skeleton: dict = Field(...)
    conversation_summary: Optional[str] = None


def _sse_event(event: str, data: dict | str) -> str:
    if isinstance(data, dict):
        payload = json.dumps(data, ensure_ascii=False)
    else:
        payload = data
    return f"event: {event}\ndata: {payload}\n\n"


def _stream_response(messages: list[dict], risk: str) -> Iterable[bytes]:
    client = LLMClient()
    yield _sse_event("meta", build_meta(risk)).encode("utf-8")

    try:
        for chunk in client.stream_chat(messages):
            if chunk:
                yield _sse_event("data", chunk).encode("utf-8")
        yield _sse_event("done", {"ok": True}).encode("utf-8")
    except Exception as exc:
        yield _sse_event("done", {"ok": False, "error": str(exc)}).encode("utf-8")


@router.post("/stream")
def chat_stream(payload: ChatRequest):
    if not isinstance(payload.skeleton, dict):
        raise HTTPException(status_code=400, detail="skeleton must be an object")

    risk = classify_risk(payload.question)
    disclaimer = extra_disclaimer(risk)

    user_prompt = build_user_prompt(
        question=payload.question,
        topic=payload.topic,
        skeleton=payload.skeleton,
        conversation_summary=payload.conversation_summary,
        extra_disclaimer=disclaimer,
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    return StreamingResponse(
        _stream_response(messages, risk),
        media_type="text/event-stream",
    )
