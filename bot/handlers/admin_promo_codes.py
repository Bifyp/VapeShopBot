from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import (
    get_all_promo_codes, add_promo_code, update_promo_code, delete_promo_code
)
from keyboards.inline import back_to, btn
from aiogram.types import InlineKeyboardMarkup

router = Router()


class PromoCodeStates(StatesGroup):
    add_code = State()
    add_type = State()
    add_value = State()
    add_min_amount = State()
    edit_expires = State()
    edit_max_uses = State()


@router.callback_query(F.data == "adm:promo_codes")
async def cb_promo_codes(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "🎟 <b>Промокоды</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("📋 Список", "adm:promo_codes:list")],
            [btn("➕ Добавить", "adm:promo_codes:add")],
            [btn("◀️ Назад", "admin")],
        ])
    )
    await callback.answer()


@router.callback_query(F.data == "adm:promo_codes:list")
async def cb_promo_codes_list(callback: CallbackQuery) -> None:
    codes = await get_all_promo_codes()
    if not codes:
        await callback.message.edit_text(
            "🎟 Промокодов пока нет.",
            reply_markup=back_to("adm:promo_codes")
        )
        await callback.answer()
        return

    rows = []
    for code in codes:
        status = "✅" if code["active"] else "❌"
        discount = f"{code['discount_value']}{'%' if code['discount_type'] == 'percent' else ' zł'}"
        used = code.get("used_count", 0)
        max_uses = code.get("max_uses")
        uses_text = f" ({used}/{max_uses})" if max_uses else f" ({used})"
        rows.append([btn(
            f"{status} {code['code']} — {discount}{uses_text}",
            f"adm:promo_code:{code['id']}"
        )])

    rows.append([btn("◀️ Назад", "adm:promo_codes")])

    await callback.message.edit_text(
        "🎟 <b>Промокоды:</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:promo_code:(\d+)$"))
async def cb_promo_code_detail(callback: CallbackQuery) -> None:
    code_id = int(callback.data.split(":")[-1])
    codes = await get_all_promo_codes()
    code = next((c for c in codes if c["id"] == code_id), None)

    if not code:
        await callback.answer("Промокод не найден", show_alert=True)
        return

    status = "✅ Активен" if code["active"] else "❌ Неактивен"
    discount_type = "Процент" if code["discount_type"] == "percent" else "Фиксированная"
    expires = code.get("expires_at") or "Не ограничено"

    text = (
        f"🎟 <b>{code['code']}</b>\n\n"
        f"Тип: {discount_type}\n"
        f"Скидка: <b>{code['discount_value']}{'%' if code['discount_type'] == 'percent' else ' zł'}</b>\n"
        f"Мин. сумма: {code.get('min_order_amount', 0)} zł\n"
        f"Использовано: {code.get('used_count', 0)}"
    )

    if code.get("max_uses"):
        text += f" / {code['max_uses']}"

    text += f"\nИстекает: {expires}\nСтатус: {status}"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn("✏️ Срок действия", f"adm:promo_code:edit:expires:{code_id}")],
        [btn("✏️ Лимит использований", f"adm:promo_code:edit:max_uses:{code_id}")],
        [btn("🔄 Вкл/Выкл", f"adm:promo_code:toggle:{code_id}")],
        [btn("🗑 Удалить", f"adm:promo_code:del:{code_id}")],
        [btn("◀️ Назад", "adm:promo_codes:list")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data == "adm:promo_codes:add")
async def cb_add_promo_code(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(PromoCodeStates.add_code)
    await callback.message.edit_text("✏️ Введите код промокода (например: WELCOME10):")
    await callback.answer()


@router.message(PromoCodeStates.add_code)
async def on_promo_code(message: Message, state: FSMContext) -> None:
    code = message.text.strip().upper()
    if len(code) < 3:
        await message.answer("❌ Код должен быть минимум 3 символа")
        return

    await state.update_data(code=code)
    await state.set_state(PromoCodeStates.add_type)
    await message.answer(
        "Выберите тип скидки:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("Процент (%)", "promo_type:percent")],
            [btn("Фиксированная (zł)", "promo_type:fixed")],
        ])
    )


@router.callback_query(F.data.startswith("promo_type:"))
async def cb_promo_type(callback: CallbackQuery, state: FSMContext) -> None:
    discount_type = callback.data.split(":")[-1]
    await state.update_data(discount_type=discount_type)
    await state.set_state(PromoCodeStates.add_value)

    type_label = "процент (например: 10)" if discount_type == "percent" else "сумму в zł (например: 20)"
    await callback.message.edit_text(f"✏️ Введите {type_label}:")
    await callback.answer()


@router.message(PromoCodeStates.add_value)
async def on_promo_value(message: Message, state: FSMContext) -> None:
    try:
        value = float(message.text.replace(",", "."))
        if value <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Введите положительное число")
        return

    await state.update_data(discount_value=value)
    await state.set_state(PromoCodeStates.add_min_amount)
    await message.answer("✏️ Минимальная сумма заказа (или 0):")


@router.message(PromoCodeStates.add_min_amount)
async def on_promo_min_amount(message: Message, state: FSMContext) -> None:
    try:
        min_amount = float(message.text.replace(",", "."))
        if min_amount < 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Введите число >= 0")
        return

    data = await state.get_data()
    code_id = await add_promo_code(
        code=data["code"],
        discount_type=data["discount_type"],
        discount_value=data["discount_value"],
        min_order_amount=min_amount
    )

    await state.clear()
    await message.answer(
        f"✅ Промокод <b>{data['code']}</b> создан!",
        reply_markup=back_to("adm:promo_codes:list")
    )


@router.callback_query(F.data.startswith("adm:promo_code:toggle:"))
async def cb_toggle_promo_code(callback: CallbackQuery) -> None:
    code_id = int(callback.data.split(":")[-1])
    codes = await get_all_promo_codes()
    code = next((c for c in codes if c["id"] == code_id), None)

    if not code:
        await callback.answer("Не найден", show_alert=True)
        return

    new_active = 0 if code["active"] else 1
    await update_promo_code(code_id, active=new_active)

    status = "активен" if new_active else "неактивен"
    await callback.answer(f"Промокод теперь {status}")

    # Обновляем список
    await cb_promo_codes_list(callback)


@router.callback_query(F.data.startswith("adm:promo_code:del:"))
async def cb_delete_promo_code(callback: CallbackQuery) -> None:
    code_id = int(callback.data.split(":")[-1])
    await delete_promo_code(code_id)
    await callback.answer("✅ Промокод удален")
    await cb_promo_codes_list(callback)


@router.callback_query(F.data.regexp(r"^adm:promo_code:edit:expires:(\d+)$"))
async def cb_edit_expires(callback: CallbackQuery, state: FSMContext) -> None:
    code_id = int(callback.data.split(":")[-1])
    await state.update_data(promo_code_id=code_id)
    await state.set_state(PromoCodeStates.edit_expires)
    await callback.message.edit_text(
        "✏️ Введите срок действия промокода\n\n"
        "Формат: ГГГГ-ММ-ДД ЧЧ:ММ\n"
        "Например: 2026-12-31 23:59\n\n"
        "Или напишите 'без срока' для бессрочного промокода"
    )
    await callback.answer()


@router.message(PromoCodeStates.edit_expires)
async def on_edit_expires(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    code_id = data["promo_code_id"]

    expires_at = None
    if message.text.strip().lower() not in ("без срока", "бессрочно", "нет"):
        try:
            from datetime import datetime
            expires_at = datetime.strptime(message.text.strip(), "%Y-%m-%d %H:%M").isoformat()
        except ValueError:
            await message.answer("❌ Неверный формат даты. Используйте: ГГГГ-ММ-ДД ЧЧ:ММ")
            return

    await update_promo_code(code_id, expires_at=expires_at)
    await state.clear()

    msg = "бессрочным" if not expires_at else f"до {expires_at[:16]}"
    await message.answer(
        f"✅ Срок действия обновлен: {msg}",
        reply_markup=back_to("adm:promo_codes:list")
    )


@router.callback_query(F.data.regexp(r"^adm:promo_code:edit:max_uses:(\d+)$"))
async def cb_edit_max_uses(callback: CallbackQuery, state: FSMContext) -> None:
    code_id = int(callback.data.split(":")[-1])
    await state.update_data(promo_code_id=code_id)
    await state.set_state(PromoCodeStates.edit_max_uses)
    await callback.message.edit_text(
        "✏️ Введите максимальное количество использований\n\n"
        "Например: 100\n\n"
        "Или напишите 'без лимита' для неограниченного использования"
    )
    await callback.answer()


@router.message(PromoCodeStates.edit_max_uses)
async def on_edit_max_uses(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    code_id = data["promo_code_id"]

    max_uses = None
    if message.text.strip().lower() not in ("без лимита", "неограниченно", "нет"):
        try:
            max_uses = int(message.text.strip())
            if max_uses <= 0:
                raise ValueError
        except ValueError:
            await message.answer("❌ Введите положительное число или 'без лимита'")
            return

    await update_promo_code(code_id, max_uses=max_uses)
    await state.clear()

    msg = "без лимита" if not max_uses else f"{max_uses} раз"
    await message.answer(
        f"✅ Лимит использований обновлен: {msg}",
        reply_markup=back_to("adm:promo_codes:list")
    )
