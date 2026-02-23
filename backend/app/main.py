import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import bazi, chat

app = FastAPI(title="bazi-web")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {
        "ok": True,
        "llm_api_configured": bool(os.getenv("LLM_API_KEY")),
        "llm_model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "llm_base_url": os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
        "llm_use_chat_completions": os.getenv("LLM_USE_CHAT_COMPLETIONS", "false"),
    }


app.include_router(bazi.router, prefix="/api/bazi", tags=["bazi"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
