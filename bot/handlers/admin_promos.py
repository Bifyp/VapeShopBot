from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import (
    get_promotions, add_promotion, update_promotion, delete_promotion,
)
from keyboards.inline import promos_keyboard, promo_list_kb, promo_detail_kb, back_to

router = Router()


class PromoStates(StatesGroup):
    add_title = State()
    add_desc = State()
    edit_field = State()


@router.callback_query(F.data == "adm:promos")
async def cb_promos(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("🔥 <b>Акции</b>", reply_markup=promos_keyboard())
    await callback.answer()


@router.callback_query(F.data == "adm:promo:list")
async def cb_promo_list(callback: CallbackQuery) -> None:
    promos = await get_promotions(active_only=False)
    if not promos:
        await callback.message.edit_text("🔥 Акций пока нет.", reply_markup=back_to("adm:promos"))
    else:
        await callback.message.edit_text("🔥 <b>Выберите акцию:</b>", reply_markup=promo_list_kb(promos))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:promo:(\d+)$"))
async def cb_promo_detail(callback: CallbackQuery) -> None:
    promo_id = int(callback.data.split(":")[-1])
    promos = await get_promotions(active_only=False)
    promo = next((p for p in promos if p["id"] == promo_id), None)
    if not promo:
        await callback.answer("Не найдена", show_alert=True)
        return
    status = "✅ Активна" if promo["active"] else "❌ Скрыта"
    text = (
        f"{promo['icon']} <b>{promo['title']}</b>\n\n"
        f"📝 {promo.get('description') or '—'}\n"
        f"Статус: {status}"
    )
    await callback.message.edit_text(text, reply_markup=promo_detail_kb(promo_id))
    await callback.answer()


# --- Add ---

@router.callback_query(F.data == "adm:promo:add")
async def cb_promo_add(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(PromoStates.add_title)
    await callback.message.edit_text("✏️ Введите заголовок акции:")
    await callback.answer()


@router.message(PromoStates.add_title)
async def on_promo_title(message: Message, state: FSMContext) -> None:
    await state.update_data(title=message.text.strip())
    await state.set_state(PromoStates.add_desc)
    await message.answer("✏️ Описание (или 'пропустить'):")


@router.message(PromoStates.add_desc)
async def on_promo_desc(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    desc = "" if message.text.lower().strip() == "пропустить" else message.text.strip()
    promo_id = await add_promotion(data["title"], desc)
    await state.clear()
    await message.answer(
        f"✅ Акция <b>{data['title']}</b> добавлена (ID: {promo_id})",
        reply_markup=back_to("adm:promos"),
    )


# --- Edit ---

@router.callback_query(F.data.regexp(r"^adm:promo:edit:(\w+):(\d+)$"))
async def cb_promo_edit(callback: CallbackQuery, state: FSMContext) -> None:
    parts = callback.data.split(":")
    field = parts[3]
    promo_id = int(parts[4])
    await state.update_data(edit_promo_id=promo_id, edit_field=field)
    await state.set_state(PromoStates.edit_field)
    labels = {"title": "заголовок", "desc": "описание", "icon": "иконку (эмодзи)"}
    await callback.message.edit_text(f"✏️ Введите новый {labels.get(field, field)}:")
    await callback.answer()


@router.message(PromoStates.edit_field)
async def on_promo_edit(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    field = data["edit_field"]
    promo_id = data["edit_promo_id"]
    db_field = "description" if field == "desc" else field
    await update_promotion(promo_id, **{db_field: message.text.strip()})
    await state.clear()
    await message.answer("✅ Обновлено", reply_markup=back_to("adm:promo:list"))


# --- Toggle & Delete ---

@router.callback_query(F.data.startswith("adm:promo:toggle:"))
async def cb_promo_toggle(callback: CallbackQuery) -> None:
    promo_id = int(callback.data.split(":")[-1])
    promos = await get_promotions(active_only=False)
    promo = next((p for p in promos if p["id"] == promo_id), None)
    if not promo:
        await callback.answer("Не найдена", show_alert=True)
        return
    new_active = 0 if promo["active"] else 1
    await update_promotion(promo_id, active=new_active)
    status = "активна" if new_active else "скрыта"
    await callback.answer(f"Акция теперь {status}")
    promos = await get_promotions(active_only=False)
    await callback.message.edit_text("🔥 <b>Выберите акцию:</b>", reply_markup=promo_list_kb(promos))


@router.callback_query(F.data.startswith("adm:promo:del:"))
async def cb_promo_delete(callback: CallbackQuery) -> None:
    promo_id = int(callback.data.split(":")[-1])
    await delete_promotion(promo_id)
    await callback.answer("✅ Акция удалена")
    promos = await get_promotions(active_only=False)
    if promos:
        await callback.message.edit_text("🔥 <b>Выберите акцию:</b>", reply_markup=promo_list_kb(promos))
    else:
        await callback.message.edit_text("🔥 Акций пока нет.", reply_markup=back_to("adm:promos"))
