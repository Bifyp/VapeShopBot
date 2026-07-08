from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS, ORDER_STATUS_LABELS
from db.database import get_stats
from keyboards.inline import admin_keyboard, back_to

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет доступа")
        return
    await state.clear()
    await message.answer("🔧 <b>Админ-панель MMM.PL</b>", reply_markup=admin_keyboard())


@router.callback_query(F.data == "admin")
async def cb_admin(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    await state.clear()
    await callback.message.edit_text("🔧 <b>Админ-панель MMM.PL</b>", reply_markup=admin_keyboard())
    await callback.answer()


@router.callback_query(F.data == "adm:stats")
async def cb_stats(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    stats = await get_stats()

    text = (
        "📊 <b>Статистика</b>\n\n"
        f"👥 Пользователей: {stats['total_users']}\n"
        f"📦 Товаров: {stats['active_products']}\n"
        f"📂 Категорий: {stats['active_categories']}\n"
        f"📋 Заказов: {stats['total_orders']}\n"
        f"💰 Выручка: {stats['revenue']:.2f} zł\n"
        f"💵 Средний чек: {stats['avg_order']:.2f} zł\n"
        f"📅 За 24ч: {stats['orders_24h']}\n"
    )

    if stats.get("orders_by_status"):
        text += "\n📦 <b>По статусам:</b>\n"
        for st, cnt in stats["orders_by_status"].items():
            label = ORDER_STATUS_LABELS.get(st, st)
            text += f"  {label}: {cnt}\n"

    if stats.get("top_products"):
        text += "\n🔥 <b>Топ товаров:</b>\n"
        for i, prod in enumerate(stats["top_products"], 1):
            text += f"  {i}. {prod['name']} — {prod['sold']} шт\n"

    await callback.message.edit_text(text, reply_markup=back_to("admin"))
    await callback.answer()
