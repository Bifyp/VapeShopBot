import re
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import (
    get_categories, get_category, add_category,
    update_category, delete_category, count_products_in_category,
)
from keyboards.inline import categories_keyboard, category_list_kb, category_detail_kb, back_to

router = Router()


class CatStates(StatesGroup):
    add_name = State()
    edit_name = State()
    edit_sort = State()


@router.callback_query(F.data == "adm:categories")
async def cb_categories(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("📂 <b>Категории</b>", reply_markup=categories_keyboard())
    await callback.answer()


@router.callback_query(F.data == "adm:cat:list")
async def cb_cat_list(callback: CallbackQuery) -> None:
    cats = await get_categories(active_only=False)
    if not cats:
        await callback.message.edit_text("📂 Категорий пока нет.", reply_markup=back_to("adm:categories"))
    else:
        await callback.message.edit_text("📂 <b>Выберите категорию:</b>", reply_markup=category_list_kb(cats))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:cat:(\d+)$"))
async def cb_cat_detail(callback: CallbackQuery) -> None:
    cat_id = int(callback.data.split(":")[-1])
    cat = await get_category(cat_id)
    if not cat:
        await callback.answer("Категория не найдена", show_alert=True)
        return
    count = await count_products_in_category(cat_id)
    status = "✅ Активна" if cat["active"] else "❌ Скрыта"
    text = (
        f"📂 <b>{cat['name']}</b>\n\n"
        f"🔗 Slug: <code>{cat['slug']}</code>\n"
        f"🔢 Порядок: {cat['sort_order']}\n"
        f"📦 Товаров: {count}\n"
        f"Статус: {status}"
    )
    await callback.message.edit_text(text, reply_markup=category_detail_kb(cat_id))
    await callback.answer()


# --- Add ---

@router.callback_query(F.data == "adm:cat:add")
async def cb_cat_add(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(CatStates.add_name)
    await callback.message.edit_text("✏️ Введите название категории:")
    await callback.answer()


@router.message(CatStates.add_name)
async def on_cat_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not name:
        await message.answer("❌ Название не может быть пустым")
        return
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace(" ", "-")).strip("-")
    if not slug:
        slug = "category"
    # Add timestamp to make slug unique
    import time
    slug = f"{slug}-{int(time.time())}"
    try:
        cat_id = await add_category(name, slug)
        await state.clear()
        await message.answer(f"✅ Категория <b>{name}</b> добавлена (ID: {cat_id})", reply_markup=back_to("adm:categories"))
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


# --- Edit ---

@router.callback_query(F.data.startswith("adm:cat:edit:name:"))
async def cb_cat_edit_name(callback: CallbackQuery, state: FSMContext) -> None:
    cat_id = int(callback.data.split(":")[-1])
    await state.update_data(cat_id=cat_id)
    await state.set_state(CatStates.edit_name)
    await callback.message.edit_text("✏️ Введите новое название:")
    await callback.answer()


@router.message(CatStates.edit_name)
async def on_cat_edit_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    name = message.text.strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace(" ", "-")).strip("-")
    await update_category(data["cat_id"], name=name, slug=slug)
    await state.clear()
    await message.answer(f"✅ Название обновлено: <b>{name}</b>", reply_markup=back_to("adm:cat:list"))


@router.callback_query(F.data.startswith("adm:cat:edit:sort:"))
async def cb_cat_edit_sort(callback: CallbackQuery, state: FSMContext) -> None:
    cat_id = int(callback.data.split(":")[-1])
    await state.update_data(cat_id=cat_id)
    await state.set_state(CatStates.edit_sort)
    await callback.message.edit_text("🔢 Введите порядок сортировки (число):")
    await callback.answer()


@router.message(CatStates.edit_sort)
async def on_cat_edit_sort(message: Message, state: FSMContext) -> None:
    try:
        sort_order = int(message.text)
    except ValueError:
        await message.answer("❌ Введите число")
        return
    data = await state.get_data()
    await update_category(data["cat_id"], sort_order=sort_order)
    await state.clear()
    await message.answer(f"✅ Порядок обновлён: {sort_order}", reply_markup=back_to("adm:cat:list"))


# --- Toggle & Delete ---

@router.callback_query(F.data.startswith("adm:cat:toggle:"))
async def cb_cat_toggle(callback: CallbackQuery) -> None:
    cat_id = int(callback.data.split(":")[-1])
    cat = await get_category(cat_id)
    if not cat:
        await callback.answer("Не найдена", show_alert=True)
        return
    new_active = 0 if cat["active"] else 1
    await update_category(cat_id, active=new_active)
    status = "активна" if new_active else "скрыта"
    await callback.answer(f"Категория теперь {status}")
    cats = await get_categories(active_only=False)
    await callback.message.edit_text("📂 <b>Выберите категорию:</b>", reply_markup=category_list_kb(cats))


@router.callback_query(F.data.startswith("adm:cat:del:"))
async def cb_cat_delete(callback: CallbackQuery) -> None:
    cat_id = int(callback.data.split(":")[-1])
    count = await count_products_in_category(cat_id)
    if count > 0:
        await callback.answer(f"❌ В категории {count} товаров. Сначала удалите их.", show_alert=True)
        return
    await delete_category(cat_id)
    await callback.answer("✅ Категория удалена")
    cats = await get_categories(active_only=False)
    await callback.message.edit_text("📂 <b>Выберите категорию:</b>", reply_markup=category_list_kb(cats))
