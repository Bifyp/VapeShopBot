from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import (
    get_categories, mass_update_prices, mass_update_stock, export_data
)
from keyboards.inline import back_to, btn
from aiogram.types import InlineKeyboardMarkup, BufferedInputFile
import json
import csv
from io import StringIO

router = Router()


class MassOperationsStates(StatesGroup):
    price_category = State()
    price_percent = State()
    stock_category = State()
    stock_mode = State()
    stock_value = State()


@router.callback_query(F.data == "adm:mass_ops")
async def cb_mass_ops(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    await callback.message.edit_text(
        "⚙️ <b>Массовые операции</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("💰 Изменить цены", "adm:mass:prices")],
            [btn("📦 Изменить остатки", "adm:mass:stock")],
            [btn("📊 Экспорт данных", "adm:mass:export")],
            [btn("◀️ Назад", "admin")],
        ])
    )
    await callback.answer()


# --- Массовое изменение цен ---

@router.callback_query(F.data == "adm:mass:prices")
async def cb_mass_prices(callback: CallbackQuery, state: FSMContext) -> None:
    categories = await get_categories(active_only=False)

    text = "💰 <b>Массовое изменение цен</b>\n\nВыберите категорию или все товары:"

    rows = [[btn("🌐 Все товары", "adm:mass:price_cat:all")]]
    for cat in categories:
        rows.append([btn(f"{cat['name']}", f"adm:mass:price_cat:{cat['id']}")])
    rows.append([btn("◀️ Назад", "adm:mass_ops")])

    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:mass:price_cat:"))
async def cb_mass_price_category(callback: CallbackQuery, state: FSMContext) -> None:
    cat_id = callback.data.split(":")[-1]
    cat_id = None if cat_id == "all" else int(cat_id)

    await state.update_data(price_category_id=cat_id)
    await state.set_state(MassOperationsStates.price_percent)

    await callback.message.edit_text(
        "💰 <b>Изменение цен</b>\n\n"
        "Введите процент изменения:\n"
        "• Положительное число для увеличения (например: 10 = +10%)\n"
        "• Отрицательное число для уменьшения (например: -5 = -5%)\n\n"
        "Пример: 15 увеличит все цены на 15%"
    )
    await callback.answer()


@router.message(MassOperationsStates.price_percent)
async def on_mass_price_percent(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return

    try:
        percent = float(message.text.replace(",", "."))
        if percent == 0:
            await message.answer("❌ Процент не может быть нулевым")
            return
    except ValueError:
        await message.answer("❌ Введите число (например: 10 или -5)")
        return

    data = await state.get_data()
    cat_id = data.get("price_category_id")

    # Применяем изменения
    updated_count = await mass_update_prices(cat_id, percent)

    await state.clear()

    sign = "+" if percent > 0 else ""
    scope = "всех товаров" if cat_id is None else "товаров выбранной категории"

    await message.answer(
        f"✅ <b>Цены обновлены!</b>\n\n"
        f"Изменение: {sign}{percent}%\n"
        f"Обновлено товаров: {updated_count}\n"
        f"Охват: {scope}",
        reply_markup=back_to("adm:mass_ops")
    )


# --- Массовое изменение остатков ---

@router.callback_query(F.data == "adm:mass:stock")
async def cb_mass_stock(callback: CallbackQuery, state: FSMContext) -> None:
    categories = await get_categories(active_only=False)

    text = "📦 <b>Массовое изменение остатков</b>\n\nВыберите категорию или все товары:"

    rows = [[btn("🌐 Все товары", "adm:mass:stock_cat:all")]]
    for cat in categories:
        rows.append([btn(f"{cat['name']}", f"adm:mass:stock_cat:{cat['id']}")])
    rows.append([btn("◀️ Назад", "adm:mass_ops")])

    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:mass:stock_cat:"))
async def cb_mass_stock_category(callback: CallbackQuery, state: FSMContext) -> None:
    cat_id = callback.data.split(":")[-1]
    cat_id = None if cat_id == "all" else int(cat_id)

    await state.update_data(stock_category_id=cat_id)
    await state.set_state(MassOperationsStates.stock_mode)

    await callback.message.edit_text(
        "📦 <b>Изменение остатков</b>\n\n"
        "Выберите режим:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("📝 Установить значение", "adm:mass:stock_mode:set")],
            [btn("➕ Добавить", "adm:mass:stock_mode:add")],
            [btn("➖ Вычесть", "adm:mass:stock_mode:subtract")],
            [btn("◀️ Назад", "adm:mass:stock")],
        ])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:mass:stock_mode:"))
async def cb_mass_stock_mode(callback: CallbackQuery, state: FSMContext) -> None:
    mode = callback.data.split(":")[-1]
    await state.update_data(stock_mode=mode)
    await state.set_state(MassOperationsStates.stock_value)

    mode_texts = {
        "set": "установить для всех товаров",
        "add": "добавить к текущим остаткам",
        "subtract": "вычесть из текущих остатков"
    }

    await callback.message.edit_text(
        f"📦 <b>Изменение остатков</b>\n\n"
        f"Режим: {mode_texts.get(mode, mode)}\n\n"
        f"Введите количество (целое число):"
    )
    await callback.answer()


@router.message(MassOperationsStates.stock_value)
async def on_mass_stock_value(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return

    try:
        value = int(message.text)
        if value < 0:
            await message.answer("❌ Введите положительное число")
            return
    except ValueError:
        await message.answer("❌ Введите целое число")
        return

    data = await state.get_data()
    cat_id = data.get("stock_category_id")
    mode = data.get("stock_mode")

    # Применяем изменения
    updated_count = await mass_update_stock(cat_id, value, mode)

    await state.clear()

    mode_texts = {
        "set": f"установлено значение {value}",
        "add": f"добавлено {value}",
        "subtract": f"вычтено {value}"
    }
    scope = "всех товаров" if cat_id is None else "товаров выбранной категории"

    await message.answer(
        f"✅ <b>Остатки обновлены!</b>\n\n"
        f"Операция: {mode_texts.get(mode, mode)}\n"
        f"Обновлено товаров: {updated_count}\n"
        f"Охват: {scope}",
        reply_markup=back_to("adm:mass_ops")
    )


# --- Экспорт данных ---

@router.callback_query(F.data == "adm:mass:export")
async def cb_mass_export(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    await callback.message.edit_text(
        "📊 <b>Экспорт данных</b>\n\n"
        "Выберите таблицу для экспорта:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("👥 Пользователи", "adm:export:users")],
            [btn("📦 Товары", "adm:export:products")],
            [btn("📋 Заказы", "adm:export:orders")],
            [btn("📂 Категории", "adm:export:categories")],
            [btn("🎟️ Промокоды", "adm:export:promo_codes")],
            [btn("◀️ Назад", "adm:mass_ops")],
        ])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:export:"))
async def cb_export_table(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    table = callback.data.split(":")[-1]
    await callback.message.edit_text(f"📊 Экспортирую данные из таблицы {table}...")

    # Получаем данные
    data = await export_data(table)

    if not data:
        await callback.message.edit_text(
            f"❌ Нет данных для экспорта из таблицы {table}",
            reply_markup=back_to("adm:mass:export")
        )
        return

    # Создаем CSV
    output = StringIO()
    if data:
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    csv_content = output.getvalue().encode('utf-8-sig')  # BOM для Excel
    file = BufferedInputFile(csv_content, filename=f"{table}_export.csv")

    # Также создаем JSON
    json_content = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
    json_file = BufferedInputFile(json_content, filename=f"{table}_export.json")

    await callback.message.answer_document(
        file,
        caption=f"📊 Экспорт таблицы <b>{table}</b>\n\nФормат: CSV\nЗаписей: {len(data)}"
    )

    await callback.message.answer_document(
        json_file,
        caption=f"📊 Экспорт таблицы <b>{table}</b>\n\nФормат: JSON\nЗаписей: {len(data)}",
        reply_markup=back_to("adm:mass:export")
    )

    await callback.answer("✅ Данные экспортированы")
