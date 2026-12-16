# ai-service

Монорепа сервиса с ИИ-фичей: **бэкенд + веб-фронтенд + мобильное приложение**,
общий код между слоями, автодеплой на VPS по push в `main`.

AI-фича (сквозная): чат-ассистент — запрос идёт из веба или приложения через
общий клиент в бэкенд, бэкенд вызывает Kimi и возвращает ответ; история
диалога хранится на сервере в SQLite и видна в обоих клиентах.

## Структура

```
├── .github/workflows/deploy.yml   # CI: тесты → APK → деплой на VPS
├── docker-compose.yml             # подъём сервиса одной командой
├── .env.example                   # шаблон секретов (в git); .env — нет
└── packages/
    ├── contract/                  # openapi.yaml + JSON-схемы DTO
    │   └── schemas/               #   валидирует бэкенд (вход и выход)
    ├── shared/api-client.js       # общий JS-клиент (веб + мобилка как есть)
    ├── backend/                   # FastAPI: /api/chat, /api/health, статика
    ├── web/                       # SPA без сборки (index.html + app.js)
    └── mobile/android/            # WebView-приложение поверх ТОГО ЖЕ SPA
```

Общий код между слоями:

- `packages/shared/api-client.js` — веб и мобилка используют один файл без
  изменений (мобилка копирует его в assets Gradle-задачей `syncWebAssets`);
- `packages/contract/schemas/*.json` — одни и те же JSON-схемы валидируют
  запрос и ответ AI-фичи на бэкенде; клиенты собирают тело запроса строго
  по ним.

## Быстрый старт (локально)

Нужны Docker с Compose и git.

```bash
cp .env.example .env        # без KIMI_API_KEY сервис стартует в MOCK-режиме
docker compose up -d --build
curl http://localhost:8000/api/health
# → {"status":"ok","mock_mode":true,"model":"mock"}
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Привет!"}'
# веб-интерфейс: http://localhost:8000
```

Чтобы заработал реальный ИИ, вставьте ключ в `.env`:

```bash
KIMI_API_KEY=sk-...   # https://platform.kimi.ai
```

## Тесты

```bash
pip install -r packages/backend/requirements.txt pytest
python -m pytest packages/backend/tests -q
```

## Мобильное приложение

Нативная Android-обёртка (WebView) поверх того же SPA, что и веб — логика
одна, APK собирается в CI. Адрес API зашивается в assets при сборке:

```bash
# локально (нужны JDK 17 и Android SDK):
cd packages/mobile/android
gradle assembleDebug -PapiBaseUrl=http://<адрес-VPS>:8000
# APK: app/build/outputs/apk/debug/app-debug.apk

# в CI: workflow build-apk забирает адрес из переменной репозитория
# Settings → Secrets and variables → Actions → Variables → API_BASE_URL
```

Установите APK на телефон — сценарий тот же, что в вебе: тот же endpoint,
та же история по session_id.

## VPS: первичная настройка (один раз)

```bash
# на свежем VPS (Ubuntu):
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER   # перелогиниться
git clone <url-репозитория> /opt/ai-service
cd /opt/ai-service
cp .env.example .env && nano .env   # ключ для первого ручного старта
docker compose up -d --build
```

Дальше деплой полностью автоматический: push в `main` → workflow `deploy`
обновляет код на сервере, перезаписывает `.env` из секретов и делает
`docker compose up -d --build`. Перезагрузка VPS не страшна: у контейнера
`restart: unless-stopped`, история диалогов — в Docker-томе `ai-service-data`.

## Секреты CI (GitHub → Settings → Secrets and variables → Actions)

| Секрет | Что |
|---|---|
| `VPS_HOST` | адрес VPS |
| `VPS_USER` | пользователь SSH |
| `VPS_SSH_KEY` | приватный ключ SSH |
| `KIMI_API_KEY` | ключ Kimi API |

Переменная (Variables, не секрет): `API_BASE_URL` — адрес API для APK.

## Проверки задания (чек-лист)

- [ ] Один запрос из веба и из приложения: оба клиента → `POST /api/chat`
      одного бэкенда; ответы сравнимы (общий session_id).
- [ ] Push в `main` → во вкладке Actions зелёный прогон → изменения на
      `http://<VPS>:8000` без ручных действий.
- [ ] `sudo reboot` на VPS → после подъёма `curl http://<VPS>:8000/api/health`
      отвечает сам (docker restart policy + том с SQLite).
- [ ] APK скачан из артефактов прогона Actions (секция build-apk).
- [ ] Секреты не в репозитории: `git grep -n "sk-"` пусто; ключ живёт в
      `.env` на сервере и в GitHub Secrets.

## Переменные окружения бэкенда

| Переменная | Умолчание | Назначение |
|---|---|---|
| `KIMI_API_KEY` | пусто | нет ключа → MOCK-режим (эхо без облака) |
| `KIMI_MODEL` | `kimi-k3.1-pro-highspeed` | модель Kimi |
| `KIMI_REASONING_EFFORT` | `low` | рассуждения Kimi |
| `APP_PORT` | `8000` | порт compose снаружи |
| `DB_PATH` | `data/ai-service.db` | SQLite (в Docker — `/data/...`) |
