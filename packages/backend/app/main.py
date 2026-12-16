"""ai-service: FastAPI-бэкенд.

API и статический фронтенд на одном порту; общие JSON-схемы контракта
валидают и вход, и выход AI-фичи.
"""
import json
import os
import pathlib

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from jsonschema import Draft202012Validator
from pydantic import BaseModel, Field

from . import ai, config, store

app = FastAPI(title="ai-service", version="0.1.0")
STORE = store.Store(config.DB_PATH)


def _packages_dir():
    # Репозиторий: packages/backend/app/main.py → packages/
    return pathlib.Path(__file__).resolve().parents[2]


def _dir_from_env_or(env_name, relative):
    override = os.getenv(env_name)
    if override:
        return pathlib.Path(override)
    return _packages_dir() / relative


CONTRACT_SCHEMAS_DIR = _dir_from_env_or("CONTRACT_DIR", pathlib.Path("contract") / "schemas")
WEB_DIR = _dir_from_env_or("WEB_DIR", "web")
SHARED_DIR = _dir_from_env_or("SHARED_DIR", "shared")


def _load_schema(name):
    return json.loads((CONTRACT_SCHEMAS_DIR / name).read_text(encoding="utf-8"))


SCHEMA_CHAT_REQUEST = Draft202012Validator(_load_schema("chat-request.json"))
SCHEMA_CHAT_RESPONSE = Draft202012Validator(_load_schema("chat-response.json"))


def _validate(validator, payload, what):
    errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
    if errors:
        first = errors[0]
        where = ".".join(str(p) for p in first.path) or "(корень)"
        raise HTTPException(
            status_code=422,
            detail=f"{what} не соответствует контракту: {where}: {first.message}",
        )


class ChatRequest(BaseModel):
    model_config = {"extra": "forbid"}  # как additionalProperties: false в схеме контракта

    message: str = Field(min_length=1, max_length=8000)
    session_id: str | None = Field(default=None, max_length=64)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "mock_mode": config.MOCK_MODE,
        "model": "mock" if config.MOCK_MODE else config.KIMI_MODEL,
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    body = request.model_dump()
    _validate(SCHEMA_CHAT_REQUEST, body, "Запрос")

    session_id = request.session_id or STORE.new_session()
    STORE.add_message(session_id, "user", request.message)

    history = STORE.history(session_id, config.MAX_HISTORY)
    messages = [{"role": "system", "content": ai.SYSTEM_PROMPT}] + history

    try:
        result = ai.chat_completion(messages)
    except Exception as exc:  # сеть/провайдер — честный 502, не облако роняет сервис
        raise HTTPException(status_code=502, detail=f"Модель недоступна: {exc}")

    STORE.add_message(session_id, "assistant", result["content"])

    response = {
        "reply": result["content"],
        "session_id": session_id,
        "model": "mock" if config.MOCK_MODE else config.KIMI_MODEL,
        "tokens": result["usage"],
    }
    _validate(SCHEMA_CHAT_RESPONSE, response, "Ответ")
    return response


# Статика: общий клиент — из packages/shared, SPA — из packages/web.
# Монтируется последним, чтобы /api/* разбирался раньше.
if SHARED_DIR.exists():
    app.mount("/shared", StaticFiles(directory=SHARED_DIR), name="shared")
if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
