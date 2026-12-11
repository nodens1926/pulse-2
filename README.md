# Описание
Pulse Search - это поисковая система с поддержкой семантического поиска и векторизации документов. 
Проект использует комбинацию TF-IDF и SBERT для точного ранжирования результатов, поддерживает русский и английский языки.

# Ключевые возможности
    - Гибридный поиск: TF-IDF (быстро) + SBERT (точно)

    - Индексация сайтов: Сканирование до 10 страниц на сайт

    - Семантический поиск: Понимание смысла, а не только ключевых слов

    - Похожие страницы: Рекомендации на основе семантической близости

    - Асинхронная индексация: Celery для фоновой обработки

    - Современный UI: React + TailwindCSS

# Технологический стек
Backend
Компонент	Технология	Версия
Веб-фреймворк	FastAPI	0.104.1
ORM	SQLAlchemy	2.0.23
База данных	PostgreSQL + pgvector	latest
Кэш/брокер	Redis	7-alpine
Асинхронные задачи	Celery	5.3.4
ML/Поиск	Sentence Transformers	2.3.0
Токенизация (RU)	pymorphy3	2.0.6
Токенизация (EN)	spaCy	3.7.2
Вычисления	NumPy, SciPy	1.24.3, 1.11.4

Frontend
Компонент	Технология	Версия
Фреймворк	React	18.2.0
Сборщик	Vite	8.1.0
Стили	TailwindCSS	4.3.1
Маршрутизация	React Router DOM	6.22.0
HTTP-клиент	Axios	1.6.0
Веб-сервер	Nginx	latest

# Полная инструкция для запуска и проверки работоспособности
1) Скачать репозиторий
  git clone https://github.com/nodens1926/pulse-2
2) Перейти в него и создать .htpasswd в папке frontend
  cd pulse-2/frontend
touch .htpasswd
3) Заполнить .htpasswd (Хеш можно создать с помощью bcrypt, я использовал https://bcrypt-generator.com/)
  admin:твой_хеш
4) Перейти в корень проекта и запустить в докере
  docker compose up -d --build
5) Проверить статус
  docker compose ps
6) Проверить работоспособность, открыть:
  http://localhost/ - главная страница сайта
  http://localhost/admin - админка
  http://localhost:8000/docs#/ - свагер
7) Через админку добавить любой сайт на индексацию (напр. https://www.docker.com/)
8) Запустить переиндексацию чтобы сразу увидеть результаты
  curl -X POST http://localhost:8000/api/reindex

# Структура докер-контейнеров, общая архитектура, наполнение БД
Находятся в папке docs в корне

# Запустить все сервисы в фоне
docker compose up -d

# Запустить с пересборкой образов
docker compose up -d --build

# Остановить все сервисы
docker compose down

# Остановить и удалить volumes (очистить БД)
docker compose down -v

# Посмотреть логи всех сервисов
docker compose logs

# Посмотреть логи конкретного сервиса (backend/worker)
docker compose logs backend
docker compose logs worker

# Посмотреть последние N строк логов
docker compose logs --tail 50

# Следить за логами в реальном времени
docker compose logs -f

# Статус контейнеров
docker compose ps

# Проверка, что бекенд жив
curl http://localhost:8000/

# Добавить сайт на индексацию
curl -X POST http://localhost:8000/api/sites \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "name": "Example Site"}'

# Добавить сайт без указания имени (URL станет именем)
curl -X POST http://localhost:8000/api/sites \
  -H "Content-Type: application/json" \
  -d '{"url": "https://httpbin.org/html"}'
  
# Статус всех сайтов
curl http://localhost:8000/api/status

# Статус конкретного сайта (подставь ID)
curl http://localhost:8000/api/status/1

# Поиск по одному слову
curl "http://localhost:8000/api/search?q=example&limit=10"

# Поиск по фразе (пробел кодируем как %20)
curl "http://localhost:8000/api/search?q=Example%20Domain&limit=10"

# Поиск с ограничением результатов (по умолчанию 10)
curl "http://localhost:8000/api/search?q=python&limit=5"

# Переиндексация всех данных (если нужно пересчитать индексы)
curl -X POST http://localhost:8000/api/reindex

# Проверить, что данные сохранились
curl http://localhost:8000/api/status

# Проверить, что поиск работает
curl "http://localhost:8000/api/search?q=domain&limit=10"

# Версии инструментов и окружения
- Python: 3.10 (образ `python:3.10-slim`)
- Node.js: 22 (образ `node:22-alpine`)
- Docker: 24.x (или ваша версия, проверьте командой `docker --version`)
- Docker Compose: v2.x (проверьте командой `docker compose version`)
- PostgreSQL: latest (образ `ankane/pgvector:latest`)
- Redis: 7-alpine

# Протокол проверки запуска
- **Дата проверки:** 27.11.2026
- **Операционная система:** Windows 11, WSL2, Git Bash
- **Кто проверял:** Антон
- **Результат:** Проект запущен с нуля (после `docker compose down -v` и очистки кэша). 
  Все 5 контейнеров (`backend`, `frontend`, `postgres`, `redis`, `worker`) в статусе `Up`. 
  Проверка работоспособности: 
  1. Открыта главная страница `http://localhost/`. 
  2. Через админку добавлен сайт `https://www.docker.com/`. 
  3. Выполнен `curl -X POST http://localhost:8000/api/reindex`. 
  4. Поиск по запросу `docker` возвращает 10 результатов.

# Статус требований (обновляется)

| Номер | Краткая формулировка | Приоритет | Состояние |
|-------|----------------------|-----------|-----------|
| FR-1 | Поиск по запросу | Обязательно | Уже есть |
| FR-2 | Просмотр сниппета | Обязательно | Уже есть |
| FR-3 | Похожие страницы | Желательно | Уже есть |
| FR-4 | Добавление сайта | Обязательно | Уже есть |
| FR-5 | Статус индексации | Обязательно | Уже есть |
| FR-6 | Переиндексация | Обязательно | Уже есть |
| FR-7 | Автопереиндексация (раз в сутки) | Желательно | Уже есть |
| FR-8 | Статистика на главной | Желательно | Уже есть |
| FR-9 | Поддержка RU/EN | Обязательно | Уже есть |
| FR-10 | Защита админки | Желательно | Уже есть |

# Запуск тестов (после запуская в корне)

docker compose exec backend pytest tests/test_api.py -v

# Запуск через Docker Compose (два режима)

## Режим 1: Штатный запуск приложения

Запускает все сервисы (backend, frontend, postgres, redis, worker):

    docker compose up --build

После запуска откройте:

- Главная страница: http://localhost
- Админка: http://localhost/admin
- Swagger: http://localhost:8000/docs

## Режим 2: Запуск автотестов

Запускает только контейнер с тестами (сервис tests), который выполняет pytest и завершается:

    docker compose run --build --rm -T tests

Ожидаемый результат: все 4 теста проходят, контейнер завершается с кодом 0.

**Важно:** перед запуском тестов убедитесь, что сервисы postgres и redis запущены (они поднимутся автоматически, так как у tests есть depends_on).
