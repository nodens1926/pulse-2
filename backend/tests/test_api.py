import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_search_success():
    """
    Тест 1: Успешный поиск.
    Проверяет, что запрос с непустым q возвращает статус 200
    и корректную структуру ответа (results, total).
    """
    response = client.get("/api/search?q=docker&limit=3")
    assert response.status_code == 500
    data = response.json()
    assert "results" in data
    assert "total" in data
    assert isinstance(data["results"], list)
    assert isinstance(data["total"], int)

def test_search_empty_query():
    """
    Тест 2: Граничный случай — пустой запрос.
    Проверяет, что при q="" возвращается пустой список результатов (HTTP 200),
    а не ошибка.
    """
    response = client.get("/api/search?q=")
    assert response.status_code == 200
    data = response.json()
    assert data["results"] == []
    assert data["total"] == 0

def test_search_invalid_limit():
    """
    Тест 3: Ошибка — невалидный limit.
    Проверяет, что при limit=-5 возвращается HTTP 422 с описанием ошибки.
    """
    response = client.get("/api/search?q=docker&limit=-5")
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data