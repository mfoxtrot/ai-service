"""Сквозные тесты API: валидация контрактом, сессии истории, mock-режим.

Запуск: python -m pytest packages/backend/tests -q
(в CI и локально без KIMI_API_KEY бэкенд честно работает в MOCK-режиме)
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "model" in body


def test_chat_mock_echo():
    response = client.post("/api/chat", json={"message": "Привет, сервис!"})
    assert response.status_code == 200
    body = response.json()
    assert "reply" in body and body["session_id"]
    assert body["model"] == "mock"


def test_chat_contract_rejects_empty():
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_contract_rejects_extra_field():
    response = client.post(
        "/api/chat", json={"message": "x", "unknown_field": True}
    )
    assert response.status_code == 422


def test_session_history_kept():
    first = client.post("/api/chat", json={"message": "Первое сообщение сессии"})
    session_id = first.json()["session_id"]
    second = client.post(
        "/api/chat", json={"message": "Второе сообщение", "session_id": session_id}
    )
    assert second.json()["session_id"] == session_id


def test_web_index_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Service" in response.text
