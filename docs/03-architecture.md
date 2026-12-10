# Архитектура (обновление после CR-1)

## Схема компонентов, затронутых CR-1

```plantuml
@startuml
actor Администратор
participant "Backend (FastAPI)" as Backend
participant "Celery Worker" as Worker
participant "PostgreSQL" as DB

Администратор -> Backend : POST /api/sites
Backend -> DB : Создать Site (status=pending)
Backend -> Worker : index_site.delay(site_id)
Worker -> Worker : index_site (status=processing)
Worker -> Worker : chord(index_page.s(...))
Worker -> Worker : recalculate_all(site_id)
Worker -> DB : Обновить status=indexed
Worker -> Backend : POST /api/reload
Backend -> DB : Перечитать TF-IDF
@enduml