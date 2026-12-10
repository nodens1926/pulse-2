import os
os.environ["TESTING"] = "true"

import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from app import app, get_db
from models import Page
from datetime import datetime

client = TestClient(app)


@pytest.fixture
def mock_db():
    """Создаем мок для сессии БД."""
    return MagicMock()


@pytest.fixture
def mock_page():
    """Создаем фейковую страницу для возврата из БД."""
    return Page(
        id=1,
        url="https://example.com",
        title="Example Page",
        content="This is a test content about docker.",
        relevantnost=0.85
    )


@pytest.fixture
def override_db(mock_db):
    """Переопределяем зависимость get_db в FastAPI."""
    def _get_db_override():
        yield mock_db
    app.dependency_overrides[get_db] = _get_db_override
    yield
    app.dependency_overrides.clear()


def test_search_success(override_db, mock_db, mock_page):
    """
    Тест 1: Успешный поиск.
    """
    with patch("app.search", return_value=[1]):
        # Настраиваем мок: db.query(Page).filter(...).first() -> mock_page
        mock_db.query.return_value.filter.return_value.first.return_value = mock_page

        response = client.get("/api/search?q=docker&limit=3")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["results"][0]["url"] == "https://example.com"
        assert data["results"][0]["title"] == "Example Page"


def test_search_empty_query():
    """
    Тест 2: Пустой запрос.
    """
    response = client.get("/api/search?q=")
    assert response.status_code == 200
    data = response.json()
    assert data["results"] == []
    assert data["total"] == 0


def test_search_invalid_limit():
    """
    Тест 3: Невалидный limit.
    """
    response = client.get("/api/search?q=docker&limit=-5")
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data

def test_add_site_triggers_indexing(mock_db):
    """
    Тест проверяет, что при добавлении сайта вызывается задача index_site.
    """
    with patch("app.index_site") as mock_index_site:
        def _get_db_override():
            yield mock_db
        app.dependency_overrides[get_db] = _get_db_override
        
        # Настраиваем мок, чтобы сайт не существовал
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        
        # Создаем фейковый сайт для возврата
        from models import Site
        fake_site = Site(
            id=1,
            url="https://example.com",
            name="Example",
            status="pending",
            date_added=datetime.now()  # <-- добавляем дату
        )
        mock_db.refresh.return_value = None
        
        # Патчим, чтобы add_site вернул fake_site
        with patch("app.Site", return_value=fake_site):
            response = client.post("/api/sites", json={"url": "https://example.com", "name": "Example"})
        
        assert response.status_code == 200
        mock_index_site.delay.assert_called_once()
        
        app.dependency_overrides.clear()