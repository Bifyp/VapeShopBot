from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from typing import List, Dict, Any


def btn(text: str, callback_data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback_data)


BACK_ADMIN = btn("◀️ Назад", "admin")


def back_to(cb: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[btn("◀️ Назад", cb)]])


# --- Start ---

def start_keyboard(webapp_url: str = "", is_admin: bool = False) -> InlineKeyboardMarkup:
    rows = []
    if webapp_url:
        rows.append([InlineKeyboardButton(text="🛒 Открыть магазин", web_app=WebAppInfo(url=webapp_url))])
    rows.append([btn("📦 Мои заказы", "my_orders")])
    if is_admin:
        rows.append([btn("🔧 Админ-панель", "admin")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


# --- Admin main ---

def admin_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("📂 Категории", "adm:categories")],
        [btn("📦 Товары", "adm:products")],
        [btn("🔥 Акции", "adm:promos")],
        [btn("🎟 Промокоды", "adm:promo_codes")],
        [btn("📋 Заказы", "adm:orders")],
        [btn("👥 Пользователи", "adm:users")],
        [btn("⚙️ Настройки", "adm:settings")],
        [btn("🔧 Массовые операции", "adm:mass_ops")],
        [btn("📊 Статистика", "adm:stats")],
    ])


# --- Categories ---

def categories_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("📋 Список", "adm:cat:list")],
        [btn("➕ Добавить", "adm:cat:add")],
        [BACK_ADMIN],
    ])


def category_list_kb(categories: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    rows = []
    for cat in categories:
        status = "✅" if cat["active"] else "❌"
        rows.append([btn(f"{status} {cat['name']}", f"adm:cat:{cat['id']}")])
    rows.append([BACK_ADMIN])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def category_detail_kb(cat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("✏️ Имя", f"adm:cat:edit:name:{cat_id}"), btn("🔢 Порядок", f"adm:cat:edit:sort:{cat_id}")],
        [btn("🔄 Вкл/Выкл", f"adm:cat:toggle:{cat_id}")],
        [btn("🗑 Удалить", f"adm:cat:del:{cat_id}")],
        [btn("◀️ Назад", "adm:cat:list")],
    ])


# --- Products ---

def products_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("📋 Список", "adm:prod:list")],
        [btn("➕ Добавить", "adm:prod:add")],
        [BACK_ADMIN],
    ])


def product_list_kb(products: List[Dict[str, Any]], page: int = 0, per_page: int = 10) -> InlineKeyboardMarkup:
    start = page * per_page
    chunk = products[start:start + per_page]
    rows = []
    for p in chunk:
        badge = f" [{p['badge']}]" if p.get("badge") else ""
        rows.append([btn(f"{p['brand']} {p['name']}{badge} — {p['price']} zł", f"adm:prod:{p['id']}")])
    nav = []
    if page > 0:
        nav.append(btn("◀️", f"adm:prod:page:{page - 1}"))
    if start + per_page < len(products):
        nav.append(btn("▶️", f"adm:prod:page:{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([btn("◀️ Назад", "adm:products")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def product_detail_kb(prod_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("✏️ Бренд", f"adm:prod:edit:brand:{prod_id}"), btn("✏️ Имя", f"adm:prod:edit:name:{prod_id}")],
        [btn("💰 Цена", f"adm:prod:edit:price:{prod_id}"), btn("💰 Старая цена", f"adm:prod:edit:old_price:{prod_id}")],
        [btn("🏷 Бейдж", f"adm:prod:edit:badge:{prod_id}"), btn("📷 Фото", f"adm:prod:edit:photo:{prod_id}")],
        [btn("🧪 Вкус", f"adm:prod:edit:flavor:{prod_id}"), btn("💨 Никотин", f"adm:prod:edit:nicotine:{prod_id}")],
        [btn("📊 Остаток", f"adm:prod:edit:stock:{prod_id}")],
        [btn("🔄 Вкл/Выкл", f"adm:prod:toggle:{prod_id}")],
        [btn("🗑 Удалить", f"adm:prod:del:{prod_id}")],
        [btn("◀️ Назад", "adm:prod:list")],
    ])


def badge_select_kb(prod_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("🔥 HIT", f"adm:prod:badge:HIT:{prod_id}"), btn("🆕 NEW", f"adm:prod:badge:NEW:{prod_id}")],
        [btn("💸 SALE", f"adm:prod:badge:SALE:{prod_id}"), btn("❌ Убрать", f"adm:prod:badge:none:{prod_id}")],
        [btn("◀️ Назад", f"adm:prod:{prod_id}")],
    ])


# --- Promos ---

def promos_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("📋 Список", "adm:promo:list")],
        [btn("➕ Добавить", "adm:promo:add")],
        [BACK_ADMIN],
    ])


def promo_list_kb(promos: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    rows = []
    for p in promos:
        status = "✅" if p["active"] else "❌"
        rows.append([btn(f"{status} {p['icon']} {p['title']}", f"adm:promo:{p['id']}")])
    rows.append([BACK_ADMIN])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def promo_detail_kb(promo_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("✏️ Заголовок", f"adm:promo:edit:title:{promo_id}")],
        [btn("✏️ Описание", f"adm:promo:edit:desc:{promo_id}")],
        [btn("✏️ Иконка", f"adm:promo:edit:icon:{promo_id}")],
        [btn("🔄 Вкл/Выкл", f"adm:promo:toggle:{promo_id}")],
        [btn("🗑 Удалить", f"adm:promo:del:{promo_id}")],
        [btn("◀️ Назад", "adm:promo:list")],
    ])


# --- Orders ---

def orders_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [btn("⏳ Ожидают", "adm:ord:pending")],
        [btn("📦 В обработке", "adm:ord:processing")],
        [btn("📋 Все заказы", "adm:ord:all")],
        [BACK_ADMIN],
    ])


def order_list_kb(orders: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    rows = []
    status_icons = {"pending": "⏳", "confirmed": "✅", "processing": "📦", "delivered": "🚚", "cancelled": "❌"}
    for o in orders[:15]:
        icon = status_icons.get(o["status"], "❓")
        rows.append([btn(f"{icon} #{o['id']} — {o['total']} zł", f"adm:ord:{o['id']}")])
    rows.append([btn("◀️ Назад", "adm:orders")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def order_detail_kb(order_id: int, status: str) -> InlineKeyboardMarkup:
    rows = []
    transitions = {
        "pending": ("✅ Подтвердить", "confirmed"),
        "confirmed": ("📦 В обработку", "processing"),
        "processing": ("🚚 Доставлен", "delivered"),
    }
    if status in transitions:
        label, next_st = transitions[status]
        rows.append([btn(label, f"adm:ord:status:{order_id}:{next_st}")])
    if status not in ("delivered", "cancelled"):
        rows.append([btn("❌ Отменить", f"adm:ord:status:{order_id}:cancelled")])
    rows.append([btn("◀️ Назад", "adm:orders")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
