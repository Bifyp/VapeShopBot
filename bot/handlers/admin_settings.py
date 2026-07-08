from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.admin import is_admin
from db.database import get_setting, update_setting
from keyboards.inline import back_to, btn
from aiogram.types import InlineKeyboardMarkup

router = Router()


class SettingsStates(StatesGroup):
    edit_value = State()


@router.callback_query(F.data == "adm:settings")
async def cb_settings(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        return

    shop_name = await get_setting("shop_name") or "MMM.PL"
    currency = await get_setting("currency") or "zł"
    delivery_info = await get_setting("delivery_info") or "Доставка 24ч"
    min_free_delivery = await get_setting("min_free_delivery") or "200"
    min_order_amount = await get_setting("min_order_amount") or "50"
    working_hours = await get_setting("working_hours") or "Пн-Вс: 9:00-21:00"

    text = (
        "⚙️ <b>Настройки магазина</b>\n\n"
        f"🏪 Название: <b>{shop_name}</b>\n"
        f"💰 Валюта: <b>{currency}</b>\n"
        f"🚚 Инфо о доставке: {delivery_info}\n"
        f"📦 Бесплатная доставка от: <b>{min_free_delivery} {currency}</b>\n"
        f"💵 Минимальная сумма заказа: <b>{min_order_amount} {currency}</b>\n"
        f"🕒 Часы работы: {working_hours}"
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn("🏪 Название", "adm:setting:shop_name"), btn("💰 Валюта", "adm:setting:currency")],
        [btn("🚚 Инфо о доставке", "adm:setting:delivery_info")],
        [btn("📦 Бесплатная доставка от", "adm:setting:min_free_delivery")],
        [btn("💵 Минимальная сумма заказа", "adm:setting:min_order_amount")],
        [btn("🕒 Часы работы", "adm:setting:working_hours")],
        [btn("◀️ Назад", "admin")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:setting:"))
async def cb_edit_setting(callback: CallbackQuery, state: FSMContext) -> None:
    setting_key = callback.data.split(":")[-1]

    labels = {
        "shop_name": "название магазина",
        "currency": "валюту (например: zł, €, $)",
        "delivery_info": "информацию о доставке",
        "min_free_delivery": "минимальную сумму для бесплатной доставки (число)",
        "min_order_amount": "минимальную сумму заказа (число)",
        "working_hours": "часы работы (например: Пн-Вс: 9:00-21:00)",
    }

    label = labels.get(setting_key, setting_key)
    current_value = await get_setting(setting_key)

    await state.update_data(setting_key=setting_key)
    await state.set_state(SettingsStates.edit_value)

    await callback.message.edit_text(
        f"✏️ Введите новое значение для <b>{label}</b>\n\n"
        f"Текущее значение: <code>{current_value}</code>"
    )
    await callback.answer()


@router.message(SettingsStates.edit_value)
async def on_setting_value(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    setting_key = data["setting_key"]
    new_value = message.text.strip()

    # Валидация для числовых значений
    if setting_key in ("min_free_delivery", "min_order_amount"):
        try:
            float(new_value)
        except ValueError:
            await message.answer("❌ Введите число")
            return

    await update_setting(setting_key, new_value)
    await state.clear()

    labels = {
        "shop_name": "Название магазина",
        "currency": "Валюта",
        "delivery_info": "Информация о доставке",
        "min_free_delivery": "Бесплатная доставка от",
        "min_order_amount": "Минимальная сумма заказа",
        "working_hours": "Часы работы",
    }

    label = labels.get(setting_key, setting_key)

    await message.answer(
        f"✅ <b>{label}</b> обновлено на: <code>{new_value}</code>",
        reply_markup=back_to("adm:settings")
    )
