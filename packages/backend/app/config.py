"""Конфигурация бэкенда — всё из переменных окружения (секреты из .env на сервере)."""
import os

KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
KIMI_BASE_URL = os.getenv("KIMI_BASE_URL", "https://api.moonshot.ai/v1")
KIMI_MODEL = os.getenv("KIMI_MODEL", "kimi-k3.1-pro-highspeed")
KIMI_REASONING_EFFORT = os.getenv("KIMI_REASONING_EFFORT", "low")
KIMI_TIMEOUT_SECONDS = int(os.getenv("KIMI_TIMEOUT_SECONDS", "120"))

MAX_HISTORY = int(os.getenv("MAX_HISTORY", "50"))
DB_PATH = os.getenv("DB_PATH", "data/ai-service.db")

# MOCK-режим: ключа нет — честное эхо вместо облачного вызова (учебный/CI-контур).
MOCK_MODE = os.getenv("MOCK_AI", "").lower() in ("1", "true", "yes") or not KIMI_API_KEY
