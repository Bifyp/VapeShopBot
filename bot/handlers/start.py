from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery

from config import ADMIN_IDS, WEBAPP_URL
from db.database import get_or_create_user
from keyboards.inline import start_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await get_or_create_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.first_name,
        getattr(message.from_user, "last_name", None),
    )
    is_admin = message.from_user.id in ADMIN_IDS
    text = "👋 <b>Добро пожаловать в MMM.PL!</b>\n\nЖидкости, картриджи, одноразки — всё в одном месте."
    if is_admin:
        text += "\n\n🔧 У вас есть доступ к админ-панели."
    await message.answer(text, reply_markup=start_keyboard(WEBAPP_URL))
