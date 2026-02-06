# Async Web Crawler

Асинхронный веб-краулер на Python с FastAPI и PostgreSQL. Позволяет эффективно загружать страницы, рекурсивно обходить ссылки и хранить данные в базе, а также управлять процессом через REST API.

## Основные возможности

- Асинхронная загрузка страниц с контролем конкурентности.

- Рекурсивный обход ссылок с ограничением глубины и домена.

- Хранение HTML, заголовка (title) и даты последнего извлечения страниц в PostgreSQL.

- REST API для запуска краулинга, получения статуса и списка страниц.

- Обработка редиректов и нормализация URL.

- Поддержка ограничения нагрузки на домен.


## Быстрый старт (Docker)

### Клонируем репозиторий:

```bash
git clone <repo-url>
cd async-web-crawler
```


### Создаём .env из примера:
```bash
cp .env.example .env
```

### Запускаем через Docker Compose:
```bash
docker-compose up --build
```

### Приложение будет доступно на:

http://localhost:8000


### Документация API (Swagger):

http://localhost:8000/docs

## API
### Запуск краулинга

#### `POST /crawl`
```json
{
  "url": "https://example.com",
  "max_depth": 2,
  "max_concurrency": 5,
  "same_domain_only": true,
  "domain_rate_limit": 2,
  "request_timeout": 10
}
```


#### Ответ:
```json
{"message": "Crawl started"}
```


### Статус краулингов

`GET /crawl/status`

**Опциональный** фильтр `status (running | done | failed)`.
#### Ответ:
```json
[
  {
    "id": 1,
    "url": "https://example.com/",
    "status": "done",
    "pages_count": 24,
    "started_at": "2026-02-06T13:22:48.686852",
    "finished_at": "2026-02-06T13:23:03.188025"
  }
]
```

### Список страниц

`GET /pages?skip=0&limit=20&query=example`
#### Ответ:
```json
[
  {
    "url": "https://example.com/",
    "title": "Example Domain",
    "last_fetched_at": "2026-02-06T13:23:03.188025"
  }
]
```
### Получение HTML страницы

`GET /pages/html?url=https://example.com/`
#### Ответ:
```json
{
  "url": "https://example.com/",
  "html": "<!doctype html><html>...</html>",
  "fetched_at": "2026-02-06T13:23:02.108920"
}
```
## Тесты

## Запуск тестов через pytest:

`pytest tests/`


- `test_fetcher.py` – тесты загрузки страниц.

- `test_parser.py` – тесты парсинга HTML.

- `test_utils.py` – тесты нормализации URL.

## Структура проекта
```
async-web-crawler/
├─ app/
│  ├─ main.py                 # Точка входа FastAPI
│  ├─ core/
│  │  ├─ config.py            # Настройки приложения (.env)
│  │  └─ database.py          # Асинхронное подключение к PostgreSQL
│  ├─ crawler/
│  │  ├─ core.py              # Движок краулинга
│  │  ├─ fetcher.py           # Асинхронный fetcher с редиректами
│  │  ├─ parser.py            # Парсер HTML страниц
│  │  └─ utils.py             # Нормализация URL
│  ├─ api/
│  │  ├─ deps.py              # Общие зависимости FastAPI
│  │  └─ routes/
│  │     ├─ crawl.py          # Роуты для запуска краулинга
│  │     └─ pages.py          # Роуты для страниц
│  ├─ models/
│  │  ├─ crawl.py             # ORM модель краулинга
│  │  ├─ page.py              # ORM модель страницы
│  │  └─ page_link.py         # ORM модель связей страниц
│  └─ schemas/
│     ├─ crawl.py             # Pydantic схемы для краулинга
│     └─ page.py              # Pydantic схемы для страниц
├─ tests/
│  ├─ test_fetcher.py
│  ├─ test_parser.py
│  └─ test_utils.py
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
└─ .env.example
```
### Подсказки по работе

- URL нормализуются и редиректы учитываются.

- Краулер автоматически фильтрует ссылки http:// и https://.

- Для обхода ошибок 403 можно добавить кастомный User-Agent в fetcher.py.