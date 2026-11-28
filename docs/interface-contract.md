# Контракт программного интерфейса

**Версия:** 1.0  
**Дата:** 28.11.2026  
**Автор:** Антон

---

## 1. Выбор интерфейса

### Операция
**Поиск по индексированным страницам** — HTTP GET-запрос к эндпоинту `/api/search`.

### Назначение
Операция позволяет пользователю (или внешней системе) передать поисковый запрос и получить список релевантных страниц с заголовками, URL и сниппетами.

### Связь со сценарием и требованием
- **Сценарий:** [US-1](docs/01-requirements.md#us-1) — «Пользователь вводит запрос и получает список результатов».
- **Требование:** [FR-1](docs/01-requirements.md#fr-1) — «Пользователь может ввести поисковый запрос и получить список релевантных страниц».

### Реализация
- **Файл:** `backend/app.py`, функция `search_pages()` (строка ~45).
- **Маршрут:** `@app.get("/api/search", response_model=SearchResponse)`.
- **Бизнес-логика:** `backend/ml.py`, функция `search(query, db, limit)`.

## 2. Описание контракта

### 2.1. Кто вызывает и как
Операция вызывается:
- **Из фронтенда:** через Axios-запрос `GET /api/search?q={query}&limit={limit}` (файл `frontend/src/api.js`, функция `search()`).
- **Из внешней системы:** через `curl` или любой HTTP-клиент.

**Пример вызова из командной строки:**

curl "http://localhost:8000/api/search?q=docker&limit=5"

### 2.2. Входные данные

| Параметр | Тип | Обязательность | Допустимые значения | Описание |
|----------|-----|----------------|---------------------|----------|
| `q` | string | Обязательный | Любая непустая строка | Поисковый запрос (слово или фраза). |
| `limit` | integer | Необязательный | От 1 до 100 (по умолчанию 10) | Максимальное количество результатов. |

**Условия вызова:**
- Параметр `q` должен быть непустым. Если `q` пустой или состоит только из пробелов, возвращается пустой список результатов (без ошибки).
- Параметр `limit` не может быть отрицательным. Если `limit` <= 0, FastAPI вернет ошибку валидации (422).

### 2.3. Результат успешного вызова

**Формат:** JSON.

**Схема ответа (SearchResponse):**

{
  "results": [
    {
      "page_id": 1,
      "url": "https://www.docker.com/",
      "title": "Docker | Secure Sandboxes for AI Agents",
      "score": 0.85,
      "snippet": "Docker | Secure Sandboxes for AI Agents Skip to content Products..."
    }
  ],
  "total": 1
}

**Поля:**
- `results` — массив объектов с результатами поиска.
  - `page_id` (int) — ID страницы в базе данных.
  - `url` (string) — URL страницы.
  - `title` (string) — заголовок страницы.
  - `score` (float) — оценка релевантности (от 0.0 до 1.0).
  - `snippet` (string) — краткое содержание (первые 200 символов текста).
- `total` (int) — общее количество результатов.

### 2.4. Поведение при ошибке

**Характерная ошибка:** пустой поисковый запрос (`q=`).

**Поведение:** FastAPI возвращает HTTP 200 с пустым списком результатов (это не считается ошибкой, так как запрос валиден, но не имеет смысла).

**Пример ответа при пустом запросе:**

{
  "results": [],
  "total": 0
}

**Другая ошибка:** невалидный `limit` (например, `limit=-5`).

**Поведение:** FastAPI возвращает HTTP 422 (Unprocessable Entity) с описанием ошибки валидации.

**Пример ответа:**

{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": ["query", "limit"],
      "msg": "Input should be greater than or equal to 0",
      "input": "-5"
    }
  ]
}

## 3. Примеры вызовов

### 3.1. Успешный вызов

**Запрос:**

curl "http://localhost:8000/api/search?q=docker&limit=3"

**Ожидаемый результат (HTTP 200):**

{
  "results": [
    {
      "page_id": 1,
      "url": "https://www.docker.com/",
      "title": "Docker | Secure Sandboxes for AI Agents",
      "score": 0.85,
      "snippet": "Docker | Secure Sandboxes for AI Agents Skip to content..."
    },
    {
      "page_id": 5,
      "url": "https://www.docker.com/products/",
      "title": "Products | Docker",
      "score": 0.78,
      "snippet": "Products | Docker Skip to content Products Product Sandboxes..."
    },
    {
      "page_id": 7,
      "url": "https://www.docker.com/careers/",
      "title": "Docker Careers | Docker",
      "score": 0.72,
      "snippet": "Docker Careers | Docker Skip to content Products..."
    }
  ],
  "total": 3
}

### 3.2. Вызов с ошибкой (невалидный `limit`)

**Запрос:**

curl "http://localhost:8000/api/search?q=docker&limit=-5"

**Ожидаемый результат (HTTP 422):**

{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": ["query", "limit"],
      "msg": "Input should be greater than or equal to 0",
      "input": "-5"
    }
  ]
}

## 4. Проверка контракта

Для проверки контракта можно использовать Swagger UI, доступный по адресу `http://localhost:8000/docs`. В разделе `GET /api/search` можно ввести параметры и увидеть фактический ответ.

Также можно выполнить проверку через `curl` (см. примеры выше).

