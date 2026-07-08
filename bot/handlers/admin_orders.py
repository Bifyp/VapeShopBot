from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery

from handlers.admin import is_admin
from config import ORDER_STATUS_LABELS, BOT_TOKEN
from db.database import get_all_orders, get_order_by_id, update_order_status
from keyboards.inline import orders_keyboard, order_list_kb, order_detail_kb, back_to

router = Router()


@router.callback_query(F.data == "adm:orders")
async def cb_orders(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("📋 <b>Заказы</b>", reply_markup=orders_keyboard())
    await callback.answer()


@router.callback_query(F.data.in_({"adm:ord:pending", "adm:ord:processing", "adm:ord:all"}))
async def cb_order_list(callback: CallbackQuery) -> None:
    status_filter = None
    if callback.data == "adm:ord:pending":
        status_filter = "pending"
    elif callback.data == "adm:ord:processing":
        status_filter = "processing"

    orders = await get_all_orders(limit=30, status=status_filter)
    if not orders:
        title = ORDER_STATUS_LABELS.get(status_filter, "Все") if status_filter else "Все"
        await callback.message.edit_text(f"📋 {title}: заказов нет.", reply_markup=back_to("adm:orders"))
    else:
        await callback.message.edit_text("📋 <b>Выберите заказ:</b>", reply_markup=order_list_kb(orders))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:ord:(\d+)$"))
async def cb_order_detail(callback: CallbackQuery) -> None:
    order_id = int(callback.data.split(":")[-1])
    order = await get_order_by_id(order_id)
    if not order:
        await callback.answer("Заказ не найден", show_alert=True)
        return

    status_label = ORDER_STATUS_LABELS.get(order["status"], order["status"])
    text = (
        f"📋 <b>Заказ #{order['id']}</b>\n\n"
        f"👤 User: <code>{order['tg_id']}</code>\n"
        f"📞 Телефон: {order['phone']}\n"
        f"📍 Адрес: {order['address']}\n"
        f"💰 Сумма: <b>{order['total']} zł</b>\n"
        f"Статус: {status_label}\n"
        f"📅 {order['created_at'][:16]}\n\n"
        f"📦 <b>Товары:</b>\n"
    )
    for item in order.get("items", []):
        text += f"  • {item['product_name']} × {item['quantity']} — {item['price']} zł\n"

    await callback.message.edit_text(text, reply_markup=order_detail_kb(order_id, order["status"]))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:ord:status:(\d+):(\w+)$"))
async def cb_order_change_status(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")
    order_id = int(parts[3])
    new_status = parts[4]
    await update_order_status(order_id, new_status)
    label = ORDER_STATUS_LABELS.get(new_status, new_status)
    await callback.answer(f"✅ Статус: {label}")

    # Уведомляем пользователя об изменении статуса
    order = await get_order_by_id(order_id)
    if order and BOT_TOKEN:
        await _notify_user_status_change(callback.bot, order, new_status)

    if order:
        status_label = ORDER_STATUS_LABELS.get(order["status"], order["status"])
        text = (
            f"📋 <b>Заказ #{order['id']}</b>\n\n"
            f"👤 User: <code>{order['tg_id']}</code>\n"
            f"📞 Телефон: {order['phone']}\n"
            f"📍 Адрес: {order['address']}\n"
            f"💰 Сумма: <b>{order['total']} zł</b>\n"
            f"Статус: {status_label}\n"
            f"📅 {order['created_at'][:16]}\n\n"
            f"📦 <b>Товары:</b>\n"
        )
        for item in order.get("items", []):
            text += f"  • {item['product_name']} × {item['quantity']} — {item['price']} zł\n"
        await callback.message.edit_text(text, reply_markup=order_detail_kb(order_id, order["status"]))


async def _notify_user_status_change(bot: Bot, order: dict, new_status: str) -> None:
    """Уведомить пользователя об изменении статуса заказа"""
    status_messages = {
        "confirmed": "✅ <b>Заказ #{} подтвержден!</b>\n\nВаш заказ принят в обработку.",
        "processing": "📦 <b>Заказ #{} в обработке</b>\n\nМы готовим ваш заказ к отправке.",
        "delivered": "🚚 <b>Заказ #{} доставлен!</b>\n\nСпасибо за покупку! Будем рады видеть вас снова.",
        "cancelled": "❌ <b>Заказ #{} отменен</b>\n\nЕсли у вас есть вопросы, свяжитесь с нами.",
    }

    message = status_messages.get(new_status)
    if not message:
        return

    text = message.format(order["id"])
    text += f"\n\n📦 <b>Товары:</b>\n"
    for item in order.get("items", []):
        text += f"  • {item['product_name']} × {item['quantity']}\n"
    text += f"\n💰 <b>Итого: {order['total']} zł</b>"

    try:
        await bot.send_message(order["tg_id"], text)
    except Exception as e:
        print(f"Failed to notify user {order['tg_id']}: {e}")
