import json
import os
from typing import Iterable, List

import httpx


def _extract_text_from_response_event(obj: dict) -> str | None:
    # Responses API streaming events
    if obj.get("type") == "response.output_text.delta":
        return obj.get("delta")
    if obj.get("type") == "response.output_text":
        return obj.get("text")
    return None


def _extract_text_from_chat_event(obj: dict) -> str | None:
    # Chat Completions streaming events
    try:
        choices = obj.get("choices", [])
        if not choices:
            return None
        delta = choices[0].get("delta", {})
        return delta.get("content")
    except Exception:
        return None


def _iter_sse_lines(response: httpx.Response) -> Iterable[str]:
    for raw in response.iter_lines():
        if not raw:
            continue
        line = raw.decode("utf-8", errors="ignore") if isinstance(raw, bytes) else raw
        if line.startswith("data:"):
            yield line[len("data:") :].strip()


class LLMClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.use_chat = os.getenv("LLM_USE_CHAT_COMPLETIONS", "false").lower() in (
            "1",
            "true",
            "yes",
        )

    def stream_chat(self, messages: List[dict]) -> Iterable[str]:
        if not self.api_key:
            yield "[mock] 未配置 LLM_API_KEY，使用本地占位输出。"
            yield "建议先完成前端联调，再配置真实模型。"
            return

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        if self.use_chat:
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": True,
            }
            with httpx.stream("POST", url, headers=headers, json=payload, timeout=60) as r:
                r.raise_for_status()
                for data in _iter_sse_lines(r):
                    if data == "[DONE]":
                        break
                    try:
                        obj = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    text = _extract_text_from_chat_event(obj)
                    if text:
                        yield text
            return

        # Default: Responses API
        url = f"{self.base_url}/responses"
        payload = {
            "model": self.model,
            "input": messages,
            "stream": True,
        }
        with httpx.stream("POST", url, headers=headers, json=payload, timeout=60) as r:
            r.raise_for_status()
            for data in _iter_sse_lines(r):
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except json.JSONDecodeError:
                    continue
                text = _extract_text_from_response_event(obj)
                if text:
                    yield text
