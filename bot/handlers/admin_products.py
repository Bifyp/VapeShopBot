from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import (
    get_products, get_product, add_product, update_product, delete_product,
    get_categories, get_category, update_product_stock,
)
from keyboards.inline import (
    products_keyboard, product_list_kb, product_detail_kb,
    badge_select_kb, back_to,
)

router = Router()


class ProdStates(StatesGroup):
    add_category = State()
    add_brand = State()
    add_name = State()
    add_flavor = State()
    add_nicotine = State()
    add_price = State()
    add_photo = State()
    edit_field = State()


@router.callback_query(F.data == "adm:products")
async def cb_products(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("📦 <b>Товары</b>", reply_markup=products_keyboard())
    await callback.answer()


@router.callback_query(F.data == "adm:prod:list")
async def cb_prod_list(callback: CallbackQuery) -> None:
    products = await get_products(active_only=False)
    if not products:
        await callback.message.edit_text("📦 Товаров пока нет.", reply_markup=back_to("adm:products"))
    else:
        await callback.message.edit_text("📦 <b>Товары:</b>", reply_markup=product_list_kb(products))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:prod:page:(\d+)$"))
async def cb_prod_page(callback: CallbackQuery) -> None:
    page = int(callback.data.split(":")[-1])
    products = await get_products(active_only=False)
    await callback.message.edit_text("📦 <b>Товары:</b>", reply_markup=product_list_kb(products, page=page))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:prod:(\d+)$"))
async def cb_prod_detail(callback: CallbackQuery) -> None:
    prod_id = int(callback.data.split(":")[-1])
    prod = await get_product(prod_id)
    if not prod:
        await callback.answer("Товар не найден", show_alert=True)
        return
    cat = await get_category(prod["category_id"])
    cat_name = cat["name"] if cat else "?"
    status = "✅ Активен" if prod["active"] else "❌ Скрыт"
    badge = prod["badge"] or "—"
    old_p = f" <s>{prod['old_price']} zł</s>" if prod.get("old_price") else ""
    stock = prod.get("stock", 0)
    stock_status = "✅ В наличии" if stock > 0 else "❌ Нет в наличии"
    text = (
        f"📦 <b>{prod['brand']} {prod['name']}</b>\n\n"
        f"📂 Категория: {cat_name}\n"
        f"🧪 Вкус: {prod.get('flavor') or '—'}\n"
        f"💨 Никотин: {prod.get('nicotine') or '—'}\n"
        f"💰 Цена: <b>{prod['price']} zł</b>{old_p}\n"
        f"🏷 Бейдж: {badge}\n"
        f"📊 Остаток: <b>{stock} шт</b> {stock_status}\n"
        f"Статус: {status}"
    )
    if prod.get("photo_id"):
        await callback.message.delete()
        await callback.message.answer_photo(
            photo=prod["photo_id"], caption=text, reply_markup=product_detail_kb(prod_id)
        )
    else:
        await callback.message.edit_text(text, reply_markup=product_detail_kb(prod_id))
    await callback.answer()


# --- Add product ---

@router.callback_query(F.data == "adm:prod:add")
async def cb_prod_add(callback: CallbackQuery, state: FSMContext) -> None:
    cats = await get_categories(active_only=True)
    if not cats:
        await callback.message.edit_text("❌ Сначала добавьте категорию.", reply_markup=back_to("adm:products"))
        await callback.answer()
        return
    text = "📂 Введите ID категории:\n\n"
    for c in cats:
        text += f"  {c['id']} — {c['name']}\n"
    await state.set_state(ProdStates.add_category)
    await callback.message.edit_text(text)
    await callback.answer()


@router.message(ProdStates.add_category)
async def on_prod_category(message: Message, state: FSMContext) -> None:
    try:
        cat_id = int(message.text)
    except ValueError:
        await message.answer("❌ Введите число")
        return
    cat = await get_category(cat_id)
    if not cat:
        await message.answer("❌ Категория не найдена")
        return
    await state.update_data(category_id=cat_id)
    await state.set_state(ProdStates.add_brand)
    await message.answer("✏️ Бренд (например: JUUL, RELX, VUSE):")


@router.message(ProdStates.add_brand)
async def on_prod_brand(message: Message, state: FSMContext) -> None:
    await state.update_data(brand=message.text.strip())
    await state.set_state(ProdStates.add_name)
    await message.answer("✏️ Название товара:")


@router.message(ProdStates.add_name)
async def on_prod_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(ProdStates.add_flavor)
    await message.answer("🧪 Вкус (или 'пропустить'):")


@router.message(ProdStates.add_flavor)
async def on_prod_flavor(message: Message, state: FSMContext) -> None:
    val = None if message.text.lower().strip() == "пропустить" else message.text.strip()
    await state.update_data(flavor=val)
    await state.set_state(ProdStates.add_nicotine)
    await message.answer("💨 Никотин, например '3%' или '5% · 2 шт' (или 'пропустить'):")


@router.message(ProdStates.add_nicotine)
async def on_prod_nicotine(message: Message, state: FSMContext) -> None:
    val = None if message.text.lower().strip() == "пропустить" else message.text.strip()
    await state.update_data(nicotine=val)
    await state.set_state(ProdStates.add_price)
    await message.answer("💰 Цена (число в zł):")


@router.message(ProdStates.add_price)
async def on_prod_price(message: Message, state: FSMContext) -> None:
    try:
        price = float(message.text.replace(",", "."))
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Введите положительное число")
        return
    await state.update_data(price=price)
    await state.set_state(ProdStates.add_photo)
    await message.answer("📷 Отправьте фото товара или 'пропустить':")


@router.message(ProdStates.add_photo)
async def on_prod_photo(message: Message, state: FSMContext) -> None:
    photo_id = None
    if message.photo:
        photo_id = message.photo[-1].file_id
    elif message.text and message.text.lower().strip() != "пропустить":
        await message.answer("❌ Отправьте фото или напишите 'пропустить'")
        return

    data = await state.get_data()
    prod_id = await add_product(
        category_id=data["category_id"],
        brand=data["brand"],
        name=data["name"],
        price=data["price"],
        flavor=data.get("flavor"),
        nicotine=data.get("nicotine"),
        photo_id=photo_id,
    )
    await state.clear()
    await message.answer(
        f"✅ Товар <b>{data['brand']} {data['name']}</b> добавлен (ID: {prod_id})",
        reply_markup=back_to("adm:products"),
    )


# --- Edit fields ---

@router.callback_query(F.data.regexp(r"^adm:prod:edit:(\w+):(\d+)$"))
async def cb_prod_edit(callback: CallbackQuery, state: FSMContext) -> None:
    parts = callback.data.split(":")
    field = parts[3]
    prod_id = int(parts[4])
    await state.update_data(edit_prod_id=prod_id, edit_field=field)
    await state.set_state(ProdStates.edit_field)
    labels = {
        "brand": "бренд", "name": "название", "flavor": "вкус",
        "nicotine": "никотин", "price": "цену", "old_price": "старую цену",
        "photo": "фото", "stock": "остаток (количество)",
    }
    label = labels.get(field, field)
    if field == "photo":
        await callback.message.answer("📷 Отправьте новое фото:")
    else:
        await callback.message.answer(f"✏️ Введите новый {label}:")
    await callback.answer()


@router.message(ProdStates.edit_field)
async def on_prod_edit(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    prod_id = data["edit_prod_id"]
    field = data["edit_field"]

    if field == "photo":
        if not message.photo:
            await message.answer("❌ Отправьте фото")
            return
        await update_product(prod_id, photo_id=message.photo[-1].file_id)
    elif field in ("price", "old_price"):
        try:
            val = float(message.text.replace(",", "."))
            if val < 0:
                raise ValueError
        except ValueError:
            await message.answer("❌ Введите число")
            return
        await update_product(prod_id, **{field: val})
    elif field == "stock":
        try:
            val = int(message.text)
            if val < 0:
                raise ValueError
        except ValueError:
            await message.answer("❌ Введите целое число >= 0")
            return
        await update_product_stock(prod_id, val)
    else:
        await update_product(prod_id, **{field: message.text.strip()})

    await state.clear()
    await message.answer("✅ Обновлено", reply_markup=back_to("adm:prod:list"))


# --- Badge ---

@router.callback_query(F.data.startswith("adm:prod:edit:badge:"))
async def cb_prod_badge_select(callback: CallbackQuery) -> None:
    prod_id = int(callback.data.split(":")[-1])
    await callback.message.edit_text("🏷 Выберите бейдж:", reply_markup=badge_select_kb(prod_id))
    await callback.answer()


@router.callback_query(F.data.regexp(r"^adm:prod:badge:(\w+):(\d+)$"))
async def cb_prod_set_badge(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")
    badge_val = parts[3]
    prod_id = int(parts[4])
    if badge_val == "none":
        badge_val = None
    await update_product(prod_id, badge=badge_val)
    await callback.answer(f"✅ Бейдж {'убран' if not badge_val else badge_val}")
    products = await get_products(active_only=False)
    await callback.message.edit_text("📦 <b>Товары:</b>", reply_markup=product_list_kb(products))


# --- Toggle & Delete ---

@router.callback_query(F.data.startswith("adm:prod:toggle:"))
async def cb_prod_toggle(callback: CallbackQuery) -> None:
    prod_id = int(callback.data.split(":")[-1])
    prod = await get_product(prod_id)
    if not prod:
        await callback.answer("Не найден", show_alert=True)
        return
    new_active = 0 if prod["active"] else 1
    await update_product(prod_id, active=new_active)
    status = "активен" if new_active else "скрыт"
    await callback.answer(f"Товар теперь {status}")
    products = await get_products(active_only=False)
    await callback.message.edit_text("📦 <b>Товары:</b>", reply_markup=product_list_kb(products))


@router.callback_query(F.data.startswith("adm:prod:del:"))
async def cb_prod_delete(callback: CallbackQuery) -> None:
    prod_id = int(callback.data.split(":")[-1])
    await delete_product(prod_id)
    await callback.answer("✅ Товар удалён")
    products = await get_products(active_only=False)
    await callback.message.edit_text("📦 <b>Товары:</b>", reply_markup=product_list_kb(products))
