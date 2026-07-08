from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import get_db, search_user, block_user, get_users_segment
from keyboards.inline import back_to, btn
from aiogram.types import InlineKeyboardMarkup

router = Router()


class BroadcastStates(StatesGroup):
    message_text = State()
    segment_selected = State()


class UserSearchStates(StatesGroup):
    search_query = State()


@router.callback_query(F.data == "adm:users")
async def cb_users(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    db = await get_db()

    # Статистика пользователей
    cur = await db.execute("SELECT COUNT(*) FROM users")
    total_users = (await cur.fetchone())[0]

    cur = await db.execute(
        """SELECT COUNT(DISTINCT tg_id) FROM orders
           WHERE status IN ('confirmed','processing','delivered')"""
    )
    users_with_orders = (await cur.fetchone())[0]

    cur = await db.execute(
        "SELECT COUNT(DISTINCT tg_id) FROM orders WHERE created_at >= datetime('now', '-7 days')"
    )
    active_7d = (await cur.fetchone())[0]

    text = (
        "👥 <b>Пользователи</b>\n\n"
        f"Всего: {total_users}\n"
        f"С заказами: {users_with_orders}\n"
        f"Активных за 7 дней: {active_7d}\n"
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn("📋 Список пользователей", "adm:users:list")],
        [btn("🔍 Поиск пользователя", "adm:users:search")],
        [btn("📢 Рассылка", "adm:broadcast")],
        [btn("◀️ Назад", "admin")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "adm:users:list")
async def cb_users_list(callback: CallbackQuery) -> None:
    db = await get_db()

    # Последние 20 пользователей
    cur = await db.execute(
        """SELECT u.tg_id, u.username, u.first_name,
           COUNT(o.id) as order_count,
           COALESCE(SUM(CASE WHEN o.status IN ('confirmed','processing','delivered') THEN o.total ELSE 0 END), 0) as total_spent
           FROM users u
           LEFT JOIN orders o ON u.tg_id = o.tg_id
           GROUP BY u.tg_id
           ORDER BY u.created_at DESC
           LIMIT 20"""
    )
    users = await cur.fetchall()

    if not users:
        await callback.message.edit_text(
            "👥 Пользователей пока нет.",
            reply_markup=back_to("adm:users")
        )
        await callback.answer()
        return

    rows = []
    for user in users:
        tg_id, username, first_name, order_count, total_spent = user
        name = username or first_name or f"ID{tg_id}"
        info = f"{name} — {order_count} зак., {total_spent:.0f} zł"
        rows.append([btn(info, f"adm:user:{tg_id}")])

    rows.append([btn("◀️ Назад", "adm:users")])

    await callback.message.edit_text(
        "👥 <b>Последние пользователи:</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data == "adm:users:search")
async def cb_users_search(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(UserSearchStates.search_query)
    await callback.message.edit_text(
        "🔍 <b>Поиск пользователя</b>\n\n"
        "Введите:\n"
        "• Telegram ID (например: 123456789)\n"
        "• Username (например: @username или username)\n"
        "• Имя или фамилию"
    )
    await callback.answer()


@router.message(UserSearchStates.search_query)
async def on_user_search(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return

    query = message.text.strip().replace("@", "")
    users = await search_user(query)

    if not users:
        await message.answer(
            "❌ Пользователи не найдены",
            reply_markup=back_to("adm:users")
        )
        await state.clear()
        return

    rows = []
    for user in users:
        name = user.get("username") or user.get("first_name") or f"ID{user['tg_id']}"
        blocked_icon = "🚫" if user.get("blocked") else ""
        rows.append([btn(f"{blocked_icon} {name} (ID: {user['tg_id']})", f"adm:user:{user['tg_id']}")])

    rows.append([btn("◀️ Назад", "adm:users")])

    await message.answer(
        f"🔍 <b>Найдено пользователей: {len(users)}</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await state.clear()


@router.callback_query(F.data.regexp(r"^adm:user:(\d+)$"))
async def cb_user_detail(callback: CallbackQuery) -> None:
    tg_id = int(callback.data.split(":")[-1])
    db = await get_db()

    # Информация о пользователе
    cur = await db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
    user = await cur.fetchone()

    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return

    user = dict(user)

    # Статистика заказов
    cur = await db.execute(
        """SELECT COUNT(*), COALESCE(SUM(total), 0)
           FROM orders WHERE tg_id = ? AND status IN ('confirmed','processing','delivered')""",
        (tg_id,)
    )
    orders_count, total_spent = await cur.fetchone()

    cur = await db.execute(
        "SELECT COUNT(*) FROM orders WHERE tg_id = ? AND status = 'pending'",
        (tg_id,)
    )
    pending_orders = (await cur.fetchone())[0]

    name = user.get("username") or user.get("first_name") or f"ID{tg_id}"
    blocked_status = "🚫 Заблокирован" if user.get("blocked") else "✅ Активен"
    text = (
        f"👤 <b>{name}</b>\n\n"
        f"ID: <code>{tg_id}</code>\n"
        f"Username: @{user.get('username') or '—'}\n"
        f"Имя: {user.get('first_name') or '—'}\n"
        f"Фамилия: {user.get('last_name') or '—'}\n"
        f"Регистрация: {user.get('created_at', '')[:10]}\n"
        f"Статус: {blocked_status}\n\n"
        f"📊 <b>Статистика:</b>\n"
        f"Заказов: {orders_count}\n"
        f"Потрачено: {total_spent:.2f} zł\n"
        f"Ожидают: {pending_orders}\n"
    )

    block_btn_text = "✅ Разблокировать" if user.get("blocked") else "🚫 Заблокировать"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn("📋 История заказов", f"adm:user:orders:{tg_id}")],
        [btn(block_btn_text, f"adm:user:block:{tg_id}")],
        [btn("◀️ Назад", "adm:users:list")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:user:orders:(\d+)$"))
async def cb_user_orders(callback: CallbackQuery) -> None:
    tg_id = int(callback.data.split(":")[-1])

    from db.database import get_orders_by_user
    orders = await get_orders_by_user(tg_id, limit=10)

    if not orders:
        await callback.message.edit_text(
            "📋 У пользователя нет заказов.",
            reply_markup=back_to(f"adm:user:{tg_id}")
        )
        await callback.answer()
        return

    from config import ORDER_STATUS_LABELS
    rows = []
    status_icons = {"pending": "⏳", "confirmed": "✅", "processing": "📦", "delivered": "🚚", "cancelled": "❌"}

    for order in orders:
        icon = status_icons.get(order["status"], "❓")
        date = order["created_at"][:10]
        rows.append([btn(
            f"{icon} #{order['id']} — {order['total']} zł ({date})",
            f"adm:ord:{order['id']}"
        )])

    rows.append([btn("◀️ Назад", f"adm:user:{tg_id}")])

    await callback.message.edit_text(
        "📋 <b>История заказов:</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:user:block:(\d+)$"))
async def cb_user_block(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    tg_id = int(callback.data.split(":")[-1])
    db = await get_db()

    # Получаем текущий статус
    cur = await db.execute("SELECT blocked FROM users WHERE tg_id = ?", (tg_id,))
    row = await cur.fetchone()

    if not row:
        await callback.answer("Пользователь не найден", show_alert=True)
        return

    current_blocked = row[0]
    new_blocked = not current_blocked

    # Блокируем/разблокируем
    await block_user(tg_id, new_blocked)

    status_text = "заблокирован" if new_blocked else "разблокирован"
    await callback.answer(f"✅ Пользователь {status_text}")

    # Обновляем информацию о пользователе
    await cb_user_detail(callback)


@router.callback_query(F.data == "adm:broadcast")
async def cb_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return

    await callback.message.edit_text(
        "📢 <b>Рассылка сообщений</b>\n\n"
        "Выберите сегмент пользователей:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("👥 Всем пользователям", "adm:broadcast:segment:all")],
            [btn("🛒 С заказами", "adm:broadcast:segment:with_orders")],
            [btn("🆕 Без заказов", "adm:broadcast:segment:no_orders")],
            [btn("⚡ Активные за 7 дней", "adm:broadcast:segment:active_7d")],
            [btn("◀️ Назад", "adm:users")],
        ])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:broadcast:segment:"))
async def cb_broadcast_segment(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return

    segment = callback.data.split(":")[-1]
    await state.update_data(broadcast_segment=segment)
    await state.set_state(BroadcastStates.message_text)

    segment_names = {
        "all": "всем пользователям",
        "with_orders": "пользователям с заказами",
        "no_orders": "пользователям без заказов",
        "active_7d": "активным за 7 дней"
    }

    await callback.message.edit_text(
        f"📢 <b>Рассылка: {segment_names.get(segment, segment)}</b>\n\n"
        "Введите текст сообщения для отправки.\n\n"
        "⚠️ Сообщение будет отправлено выбранному сегменту пользователей!"
    )
    await callback.answer()


@router.message(BroadcastStates.message_text)
async def on_broadcast_message(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return

    text = message.text.strip()
    if not text:
        await message.answer("❌ Сообщение не может быть пустым")
        return

    data = await state.get_data()
    segment = data.get("broadcast_segment", "all")

    # Получаем количество пользователей в сегменте
    user_ids = await get_users_segment(segment)

    segment_names = {
        "all": "всем пользователям",
        "with_orders": "пользователям с заказами",
        "no_orders": "пользователям без заказов",
        "active_7d": "активным за 7 дней"
    }

    # Подтверждение
    await state.update_data(broadcast_text=text, user_ids=user_ids)
    await message.answer(
        f"📢 <b>Предпросмотр рассылки</b>\n\n"
        f"Сегмент: {segment_names.get(segment, segment)}\n"
        f"Получателей: {len(user_ids)}\n\n"
        f"<b>Текст:</b>\n{text}\n\n"
        "Отправить это сообщение?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("✅ Да, отправить", "adm:broadcast:confirm")],
            [btn("❌ Отмена", "adm:users")],
        ])
    )


@router.callback_query(F.data == "adm:broadcast:confirm")
async def cb_broadcast_confirm(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        return

    data = await state.get_data()
    text = data.get("broadcast_text")
    user_ids = data.get("user_ids", [])

    if not text or not user_ids:
        await callback.answer("Ошибка: данные не найдены", show_alert=True)
        return

    await callback.message.edit_text("📢 Начинаю рассылку...")

    sent = 0
    failed = 0

    for tg_id in user_ids:
        try:
            await callback.bot.send_message(tg_id, text)
            sent += 1
        except Exception as e:
            failed += 1
            print(f"Failed to send to {tg_id}: {e}")

    await state.clear()

    result_text = (
        f"✅ <b>Рассылка завершена!</b>\n\n"
        f"Отправлено: {sent}\n"
        f"Ошибок: {failed}"
    )

    await callback.message.edit_text(result_text, reply_markup=back_to("adm:users"))
    await callback.answer()
