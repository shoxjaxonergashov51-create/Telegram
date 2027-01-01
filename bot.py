import asyncio
import json
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "BOT_TOKENINGIZNI_QO'YING")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))
MINI_APP_URL = os.getenv("MINI_APP_URL", "https://sizning-sayt.netlify.app/")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="🎯 Darajani aniqlash",
                    web_app=WebAppInfo(url=MINI_APP_URL),
                )
            ]
        ],
        resize_keyboard=True,
    )
    await message.answer(
        "Testdan o'tib, darajangizni bilish uchun tugmani bosing:",
        reply_markup=kb,
    )


@dp.message(F.web_app_data)
async def handle_webapp_data(message: Message) -> None:
    data = json.loads(message.web_app_data.data)

    name = data.get("name", "Noma'lum")
    phone = data.get("phone", "-")
    level = data.get("level", "-")
    score = data.get("score", 0)
    total = data.get("total", 5)
    seats = int(data.get("seats", 0))
    group_title = data.get("groupTitle", level)
    tg_user = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"

    seat_text = f"Joy bor ({seats} o'rin)" if seats > 0 else "Joy yo'q (kutish ro'yxati)"

    # 1-xabar ADMINGA: test natijasi + guruhda joy bormi-yo'qmi
    await bot.send_message(
        ADMIN_ID,
        f"📩 <b>Yangi test natijasi</b>\n"
        f"👤 {name} ({tg_user})\n"
        f"📞 {phone}\n"
        f"📊 Daraja: <b>{level}</b> ({score}/{total})\n"
        f"🏫 {group_title}\n"
        f"🪑 {seat_text}",
        parse_mode="HTML",
    )

    btn_text = "Bepul darsga qo'shilish" if seats > 0 else "Kutish ro'yxatiga yozilish"
    cb_data = f"confirm:{'trial' if seats > 0 else 'wait'}:{level}:{phone}"

    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=btn_text, callback_data=cb_data)]]
    )
    await message.answer(
        f"Natijangiz: <b>{level}</b> ({score}/{total}).\n"
        f"Holat: <b>{seat_text}</b>.",
        reply_markup=kb,
        parse_mode="HTML",
    )


@dp.callback_query(F.data.startswith("confirm:"))
async def handle_confirm(callback: CallbackQuery) -> None:
    _, mode, level, phone = callback.data.split(":", maxsplit=3)
    user = callback.from_user
    tg_user = f"@{user.username}" if user.username else f"ID: {user.id}"
    label = "BEPUL DARSGA QO'SHILISH" if mode == "trial" else "KUTISH RO'YXATIGA YOZILISH"

    # 2-xabar ADMINGA: yakuniy tasdiq
    await bot.send_message(
        ADMIN_ID,
        f"✅ <b>{label}</b>\n"
        f"👤 {user.full_name} ({tg_user})\n"
        f"📞 {phone}\n"
        f"📊 Daraja: <b>{level}</b>",
        parse_mode="HTML",
    )

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Adminga yuborildi!")
    await callback.message.answer("Arizangiz yuborildi, admin tez orada bog'lanadi.")


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
