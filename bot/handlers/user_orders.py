from aiogram import Router, F
from aiogram.types import CallbackQuery

from db.database import get_orders_by_user, get_order_by_id
from config import ORDER_STATUS_LABELS
from keyboards.inline import back_to, btn
from aiogram.types import InlineKeyboardMarkup

router = Router()


@router.callback_query(F.data == "my_orders")
async def cb_my_orders(callback: CallbackQuery) -> None:
    """Показать список заказов пользователя"""
    orders = await get_orders_by_user(callback.from_user.id, limit=10)

    if not orders:
        await callback.message.edit_text(
            "📦 <b>У вас пока нет заказов</b>\n\nОформите первый заказ в нашем магазине!",
            reply_markup=back_to("start")
        )
        await callback.answer()
        return

    text = "📦 <b>Ваши заказы:</b>\n\n"
    rows = []

    status_icons = {
        "pending": "⏳",
        "confirmed": "✅",
        "processing": "📦",
        "delivered": "🚚",
        "cancelled": "❌"
    }

    for order in orders:
        icon = status_icons.get(order["status"], "❓")
        status_label = ORDER_STATUS_LABELS.get(order["status"], order["status"])
        date = order["created_at"][:10]

        rows.append([btn(
            f"{icon} #{order['id']} — {order['total']} zł ({date})",
            f"user_order:{order['id']}"
        )])

    rows.append([btn("◀️ Назад", "start")])

    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.regexp(r"^user_order:(\d+)$"))
async def cb_user_order_detail(callback: CallbackQuery) -> None:
    """Показать детали заказа пользователя"""
    order_id = int(callback.data.split(":")[-1])
    order = await get_order_by_id(order_id)

    if not order:
        await callback.answer("Заказ не найден", show_alert=True)
        return

    if order["tg_id"] != callback.from_user.id:
        await callback.answer("Это не ваш заказ", show_alert=True)
        return

    status_label = ORDER_STATUS_LABELS.get(order["status"], order["status"])
    status_icons = {
        "pending": "⏳",
        "confirmed": "✅",
        "processing": "📦",
        "delivered": "🚚",
        "cancelled": "❌"
    }
    icon = status_icons.get(order["status"], "❓")

    text = (
        f"📋 <b>Заказ #{order['id']}</b>\n\n"
        f"📅 Дата: {order['created_at'][:16]}\n"
        f"📞 Телефон: {order['phone']}\n"
        f"📍 Адрес: {order['address']}\n"
        f"Статус: {icon} <b>{status_label}</b>\n\n"
        f"📦 <b>Товары:</b>\n"
    )

    for item in order.get("items", []):
        text += f"  • {item['product_name']} × {item['quantity']} — {item['price']} zł\n"

    text += f"\n💰 <b>Итого: {order['total']} zł</b>"

    await callback.message.edit_text(text, reply_markup=back_to("my_orders"))
    await callback.answer()


@router.callback_query(F.data == "start")
async def cb_back_to_start(callback: CallbackQuery) -> None:
    """Вернуться в главное меню"""
    from config import ADMIN_IDS, WEBAPP_URL
    from keyboards.inline import start_keyboard

    is_admin = callback.from_user.id in ADMIN_IDS
    text = "👋 <b>Добро пожаловать в MMM.PL!</b>\n\nЖидкости, картриджи, одноразки — всё в одном месте."
    if is_admin:
        text += "\n\n🔧 У вас есть доступ к админ-панели."

    await callback.message.edit_text(text, reply_markup=start_keyboard(WEBAPP_URL, is_admin))
    await callback.answer()
