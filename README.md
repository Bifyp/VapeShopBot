<div align="center">

~~~text
██████╗ ██████╗  ██████╗      ██╗███████╗ ██████╗████████╗
██╔══██╗██╔══██╗██╔═══██╗     ██║██╔════╝██╔════╝╚══██╔══╝
██████╔╝██████╔╝██║   ██║     ██║█████╗  ██║        ██║
██╔══██╗██╔══██╗██║   ██║██   ██║██╔══╝  ██║        ██║
██████╔╝██║  ██║╚██████╔╝╚█████╔╝███████╗╚██████╗   ██║
╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚════╝ ╚══════╝ ╚═════╝   ╚═╝
~~~

**// VAPESHOPBOT · PROJECT README**

*source · setup · architecture · security*

[![README style](https://img.shields.io/badge/README-Codex%20Style-00D9FF?style=for-the-badge)](https://github.com/Bifyp/codex-agent-workbench)

</div>

---

## > PROJECT.STATUS

| FIELD | VALUE |
|:--|:--|
| Repository | Bifyp/VapeShopBot |
| Documentation | Russian README + English README.en.md |
| Secrets | Never commit tokens, keys, sessions, or .env files |

## > PROJECT.DOCUMENTATION

<div align="center">

```
██╗   ██╗ █████╗ ██████╗ ███████╗███████╗██╗  ██╗ ██████╗ ██████╗ ██████╗  ██████╗ ████████╗
██║   ██║██╔══██╗██╔══██╗██╔════╝██╔════╝██║  ██║██╔═══██╗██╔══██╗██╔══██╗██╔═══██╗╚══██╔══╝
██║   ██║███████║██████╔╝█████╗  ███████╗███████║██║   ██║██████╔╝██████╔╝██║   ██║   ██║   
╚██╗ ██╔╝██╔══██║██╔═══╝ ██╔══╝  ╚════██║██╔══██║██║   ██║██╔═══╝ ██╔══██╗██║   ██║   ██║   
 ╚████╔╝ ██║  ██║██║     ███████╗███████║██║  ██║╚██████╔╝██║     ██████╔╝╚██████╔╝   ██║   
  ╚═══╝  ╚═╝  ╚═╝╚═╝     ╚══════╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═════╝  ╚═════╝    ╚═╝   
```

**`// VAPESHOPBOT · TELEGRAM E-COMMERCE BOT v1.0`**

*бот · веб-приложение · админ-панель · автоматизация заказов*

---

[![Aiogram](https://img.shields.io/badge/Aiogram-3.x-blue?style=for-the-badge&logo=telegram&logoColor=white)](https://aiogram.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)

</div>

---

```
  ╔══════════════════════════════════════════════════════════════════════╗
  ║                                                                      ║
  ║   USER BOT              ║   WEB APP             ║   ADMIN PANEL      ║
  ║   ───────────────       ║   ───────────────     ║   ───────────────  ║
  ║   [ Каталог ]           ║    Каталог товаров    ║    Товары          ║
  ║   [ Корзина ]           ║    Корзина            ║    Заказы          ║
  ║   [ Заказы ]       ━━━━━║━━  Оформление    ━━━━━║━━  Пользователи    ║
  ║   [ Профиль ]           ║    Профиль            ║    Промокоды       ║
  ║                         ║                       ║    Настройки       ║
  ║  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ ║
  ║   STATUS: // ONLINE   ▌  DB: SQLite   ▌  PYTHON: 3.10+   ▌  v1.0     ║
  ╚══════════════════════════════════════════════════════════════════════╝
```

---

## `> SYSTEM.FEATURES`

| МОДУЛЬ | ОПИСАНИЕ | СТАТУС |
|:-------|:---------|:------:|
| `TELEGRAM_BOT` | Полнофункциональный бот для приема заказов | `[ACTIVE]` |
| `WEB_APP` | React-приложение с деревянным дизайном таверны | `[ACTIVE]` |
| `CATALOG_MGMT` | Управление каталогом товаров с категориями | `[ACTIVE]` |
| `CART_SYSTEM` | Корзина с расчетом итоговой стоимости | `[ACTIVE]` |
| `ORDER_FLOW` | Автоматизированная обработка заказов | `[ACTIVE]` |
| `ADMIN_PANEL` | Панель управления товарами, заказами, пользователями | `[ACTIVE]` |
| `USER_MGMT` | Управление пользователями, блокировка, статистика | `[ACTIVE]` |
| `PROMO_CODES` | Система промокодов с процентной скидкой | `[ACTIVE]` |
| `STOCK_TRACKING` | Учет остатков товаров на складе | `[ACTIVE]` |
| `NOTIFICATIONS` | Уведомления о новых заказах в Telegram | `[ACTIVE]` |
| `MASS_OPS` | Массовые операции с товарами и пользователями | `[ACTIVE]` |

---

## `> TECH.STACK`

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   BOT               BACKEND            FRONTEND                 │
│   ─────────────     ─────────────────  ─────────────────────    │
│   Aiogram 3.x       FastAPI            React 18                 │
│   SQLite            Pydantic           TypeScript               │
│   asyncio           JWT Auth           Vite                     │
│                     CORS               Tailwind CSS             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

| ТЕХНОЛОГИЯ | ВЕРСИЯ | НАЗНАЧЕНИЕ |
|:-----------|:------:|:-----------|
| `Aiogram` | 3.x | Telegram Bot API framework |
| `FastAPI` | latest | REST API backend |
| `SQLite` | — | База данных |
| `React` | 18 | Frontend фреймворк |
| `TypeScript` | 5 | Типизированный JavaScript |
| `Vite` | — | Build tool и dev server |
| `Tailwind CSS` | — | Utility-first CSS фреймворк |

---

## `> ARCHITECTURE.MAP`

```
vapeshopbot/
│
├── bot/
│   ├── main.py              точка входа бота
│   ├── handlers/            обработчики команд и событий
│   │   ├── start.py         /start команда
│   │   ├── admin.py         админ-меню
│   │   ├── admin_products.py управление товарами
│   │   ├── admin_orders.py   управление заказами
│   │   ├── admin_users.py    управление пользователями
│   │   ├── admin_promo_codes.py промокоды
│   │   ├── admin_settings.py настройки
│   │   ├── admin_mass_ops.py массовые операции
│   │   └── user_orders.py    заказы пользователя
│   ├── db/
│   │   ├── database.py      подключение к БД
│   │   ├── models.py        ORM модели
│   │   └── migrate_*.py     миграции схемы
│   └── keyboards/
│       └── inline.py        клавиатуры бота
│
├── api/
│   ├── main.py              FastAPI приложение
│   ├── auth.py              JWT аутентификация
│   └── routers/
│       ├── orders.py        API заказов
│       ├── promo_codes.py   API промокодов
│       └── settings.py      API настроек
│
└── webapp/
    ├── src/
    │   ├── App.tsx          главный компонент
    │   ├── api/client.ts    API клиент
    │   ├── components/      React компоненты
    │   ├── pages/           страницы приложения
    │   └── types.ts         TypeScript типы
    └── public/              статические файлы
```

---

## `> API.ENDPOINTS`

```
╔══════════════╦══════════════════════════════╦═══════════════════════════════════╗
║   МЕТОД      ║   ENDPOINT                   ║   ОПИСАНИЕ                        ║
╠══════════════╬══════════════════════════════╬═══════════════════════════════════╣
║  GET         ║  /api/products               ║  Получить список товаров          ║
║  GET         ║  /api/categories             ║  Получить категории               ║
║  POST        ║  /api/orders                 ║  Создать заказ                    ║
║  POST        ║  /api/promo/validate         ║  Проверить промокод               ║
╠══════════════╬══════════════════════════════╬═══════════════════════════════════╣
║  POST        ║  /api/admin/products         ║  Управление товарами              ║
║  GET         ║  /api/admin/orders           ║  Получить заказы                  ║
║  PATCH       ║  /api/admin/orders/{id}      ║  Изменить статус заказа           ║
║  POST        ║  /api/admin/promo            ║  Управление промокодами           ║
╚══════════════╩══════════════════════════════╩═══════════════════════════════════╝
                                                               требует авторизацию
```

---

## `> QUICK.START`

### 1. Клонирование репозитория

```bash
git clone <repo_url>
cd vapeshopbot
```

### 2. Запуск бота

```bash
cd bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Настройте BOT_TOKEN и ADMIN_IDS в .env
python main.py
```

### 3. Запуск API

```bash
cd api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Настройте переменные окружения
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 4. Запуск веб-приложения

```bash
cd webapp
npm install
cp .env.example .env
# Настройте VITE_API_URL
npm run dev  # http://localhost:5173
```

---

## `> DEPLOYMENT`

Инструкции по деплою на продакшн-сервер:

- [DEPLOY.md](DEPLOY.md) — полная инструкция по развертыванию
- [BACKUP.md](BACKUP.md) — настройка автоматических бэкапов
- [ADMIN_GUIDE.docx.md](ADMIN_GUIDE.docx.md) — руководство для администраторов

Скрипты:
- `deploy.sh` — автоматический деплой на сервер
- `backup_db.sh` — бэкап базы данных

---

## `> CONFIGURATION`

### Bot Environment (.env)

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789,987654321
DB_PATH=bot.db
LOG_LEVEL=INFO
```

### API Environment (.env)

```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789
ALLOWED_ORIGINS=https://your-domain.com
DB_PATH=../bot/bot.db
JWT_SECRET=your_secret_key
```

### WebApp Environment (.env)

```env
VITE_API_URL=https://api.your-domain.com
VITE_BOT_USERNAME=your_bot_username
```

---

## `> LICENSE`

```
  ALL RIGHTS RESERVED

Этот репозиторий открыт исключительно для ознакомления.
Клонирование, форк, копирование или использование кода —
полностью или частично — строго запрещено без письменного
разрешения автора.

© 2026 Bifyp
```

---

<div align="center">

```
 ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
 ░                                                    ░
 ░        // VAPESHOPBOT · TELEGRAM E-COMMERCE · v1.0 ░
 ░            CREATED: 2026                           ░
 ░                                                    ░
 ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
```

*по вопросам — свяжитесь с разработчиком*

</div>
