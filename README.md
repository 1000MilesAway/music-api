# music-api

Бэкенд музыкального мультиссылочного сервиса: принимает ссылку на трек или альбом в одной
платформе и возвращает ссылки на тот же релиз во всех остальных, плюс историю запросов,
подписки, платежи и публичные страницы для шаринга.

## Что внутри

- FastAPI, ~18 эндпоинтов: поиск по ссылке, по альбому, по текстовому запросу, публичный поиск
  для веба, пользователи Telegram, тарифы, платежи, шаринг, health-check.
- Отдельный хендлер на платформу с общим интерфейсом `MusicHandler`: Spotify, Apple Music,
  Deezer, YouTube Music, Yandex Music, MTS Music.
- Кросс-платформенная агрегация через MusicFetch с фолбэком: если агрегатор платформу не знает,
  метаданные берутся у неё самой, ищется совпадение на Spotify или Apple и уже оттуда идёт
  повторный запрос в агрегатор. Дальше добираются площадки, которых у агрегатора нет.
- MTS Music разбирается через внутренний JSON-эндпоинт Next.js: BeautifulSoup достаёт build id,
  дальше запрос в `_next/data` и скоринг совпадений по артисту, названию и альбому.
- MySQL 8 + SQLAlchemy: пользователи, роли, подписки, тарифы, платежи, история поиска с UUID,
  TTL-доступом и логом запросов. Схема и стартовые данные поднимаются при запуске.
- YooKassa: создание платежа, фоновый опрос статуса, продление подписки, запись платежа в базу.
- Квота бесплатных поисков и реферальные ссылки.

## Структура

```
app/main.py            эндпоинты и роутеры
app/multi_handler.py   оркестратор поиска по платформам
app/handlers/          по хендлеру на площадку + общий интерфейс
app/db/                модели, подключение, CRUD
app/utils/             YooKassa, логирование
alembic-миграций нет: схема создаётся из моделей
```

## Запуск

```bash
cp .env.example .env     # пароль MySQL и токены площадок
docker compose up -d music-api
```

Без докера:

```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

`docker-compose.yml` лежит в корне репозитория, но рассчитан на деплой-каталог, где рядом
стоят три каталога: `music-api`, `music-bot` и `share-service`. Для локального запуска
достаточно поднять `db` и `music-api`.

## Переменные окружения

| Переменная | Что это |
|---|---|
| `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_ROOT_PASSWORD` | база |
| `SHARE_DOMAIN` | домен, на котором живёт страница мультиссылки |
| `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` | Spotify Web API |
| `APPLE_MUSIC_TOKEN` | developer token Apple Music |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET` | OAuth для YouTube Music |
| `YANDEX_MUSIC_TOKEN` | токен Yandex Music |
| `MUSICFETCH_TOKEN` | агрегатор кросс-платформенных ссылок |
| `YOOKASSA_ID`, `YOOKASSA_TOKEN` | магазин в YooKassa |
| `PROXY_URL` | прокси для площадок, недоступных напрямую (необязательно) |
| `IS_PROD` | переключает прод-режим |

## Эндпоинты

| Метод | Путь | Что делает |
|---|---|---|
| GET | `/health` | health-check |
| POST | `/search/track` | поиск по ссылке на трек |
| POST | `/search/album` | поиск по ссылке на альбом |
| POST | `/search/audio` | поиск по распознанному аудио |
| POST | `/search/custom` | поиск по текстовому запросу |
| POST | `/search/front`, `/search/front/query` | публичный поиск для веб-страницы |
| GET | `/services/enabled` | включённые площадки |
| GET, POST, PUT | `/tg/users/`, `/tg/users/{id}` | пользователи Telegram |
| POST, DELETE | `/tg/users/services/{id}` | площадки пользователя |
| GET | `/plans` | тарифы |
| POST, DELETE | `/payment/` | создание и отмена платежа |
| POST | `/share/create`, GET `/share/get` | мультиссылки для шаринга |
| GET | `/info/daily` | дневной лог поисков |

## Связанные репозитории

- [music-tg-bot](https://github.com/1000MilesAway/music-tg-bot) - Telegram-бот поверх этого API
- [share-service](https://github.com/1000MilesAway/share-service) - веб-страница мультиссылки
