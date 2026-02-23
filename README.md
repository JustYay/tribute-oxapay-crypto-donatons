# Tribute Donations Bot

Telegram-бот для приёма и отображения донатов из [Tribute](https://t.me/tribute/app?startapp=r5GDrS2q4j9h) (карты) и [OxaPay](https://oxapay.com/?ref=61723967) (крипта). Публикует уведомления о донатах в канал с топиками (forum topics) с инлайн-кнопками для быстрого доната.

## Возможности

- Приём донатов через **Tribute** (карты) с webhook-уведомлениями
- Приём крипто-донатов через **OxaPay** (USDT, BTC, ETH, TRX и др.) с webhook-уведомлениями
- Публикация красивых сообщений в канал с топиками
- Система ачивок по сумме доната
- Инлайн-кнопки "Донат картой" / "Донат криптой" под каждым сообщением
- Команды админа: `/stats`, `/donors`, `/donate`
- SQLite для хранения истории донатов
- Docker-деплой

## Система ачивок

| Сумма (RUB) | Ачивка | Эмодзи |
|---|---|---|
| 100+ | Новичок | 👋 |
| 5 000+ | Помощник | ⭐ |
| 10 000+ | Герой | ⚡ |
| 30 000+ | Спонсор | 🏆 |
| 50 000+ | Инвестор | 💎 |
| 100 000+ | Легенда | 👑 |

## Структура проекта

```
tribute-donations-bot/
├── bot/
│   ├── main.py              # Точка входа, aiohttp + aiogram
│   ├── config.py             # Pydantic Settings
│   ├── db.py                 # SQLite CRUD
│   ├── models.py             # Pydantic модели
│   ├── achievements.py       # Система ачивок
│   ├── formatter.py          # Форматирование сообщений
│   ├── texts.py              # Все текстовые константы
│   ├── buttons.py            # Инлайн-клавиатуры
│   ├── handlers/
│   │   └── admin.py          # Команды бота (/start, /stats, /donors, /donate)
│   └── webhooks/
│       ├── tribute.py        # Webhook Tribute
│       └── oxapay.py         # Webhook OxaPay
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Быстрый старт

### 1. Подготовка сервисов

**Telegram:**
- Создай бота через [@BotFather](https://t.me/BotFather) и получи токен
- Создай канал с топиками (Forum Topics), добавь бота админом
- Узнай `CHANNEL_ID` и `DONATIONS_TOPIC_ID` (message_thread_id топика для донатов)

**Tribute:**
- Зарегистрируйся в [Tribute](https://t.me/tribute/app?startapp=r5GDrS2q4j9h)
- Создай страницу донатов
- В настройках получи API Key и укажи webhook URL: `https://yourdomain.com/webhook/tribute`

**OxaPay:**
- Зарегистрируйся на [OxaPay](https://oxapay.com/?ref=61723967)
- Создай Donation page в Dashboard
- Скопируй ссылку на donation page (например `https://pay.oxapay.com/12345678`)
- В настройках donation укажи webhook URL: `https://yourdomain.com/webhook/oxapay`
- Включи поля "Имя" и "Заметка" на странице доната

### 2. Настройка окружения

```bash
git clone https://github.com/JustYay/tribute-oxapay-crypto-donatons.git
cd tribute-donations-bot
cp .env.example .env
```

Заполни `.env`:

```env
BOT_TOKEN=your_bot_token
ADMIN_ID=your_telegram_id
CHANNEL_ID=-100xxxxxxxxxx
DONATIONS_TOPIC_ID=12345

TRIBUTE_API_KEY=your_tribute_api_key
TRIBUTE_DONATE_URL=https://t.me/tribute/app?startapp=YOUR_ID

OXAPAY_DONATE_URL=https://pay.oxapay.com/YOUR_ID

WEBHOOK_HOST=https://yourdomain.com
WEBHOOK_PORT=3020
```

### 3. Запуск

```bash
docker compose up -d --build
```

### 4. Reverse proxy (Caddy)

Пример конфигурации Caddy:

```
donation.yourdomain.com {
    reverse_proxy localhost:3020
}
```

## Команды бота

| Команда | Описание |
|---|---|
| `/start` | Приветствие и список команд |
| `/stats` | Статистика донатов (количество, суммы, топ) |
| `/donors` | Список донатеров с ачивками |
| `/donate` | Сообщение с кнопками для доната (можно использовать в группе) |

## Эндпоинты

| Путь | Описание |
|---|---|
| `GET /health` | Health check |
| `POST /webhook/telegram` | Telegram Bot webhook |
| `POST /webhook/tribute` | Tribute IPN webhook |
| `POST /webhook/oxapay` | OxaPay donation webhook |

## Стек

- Python 3.12 + [aiogram 3.x](https://github.com/aiogram/aiogram)
- [aiohttp](https://github.com/aio-libs/aiohttp) (HTTP сервер)
- [aiosqlite](https://github.com/omnilib/aiosqlite) (SQLite)
- [pydantic-settings](https://github.com/pydantic/pydantic-settings) (конфигурация)
- Docker

## Лицензия

MIT
