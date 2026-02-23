from __future__ import annotations

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from bot.config import settings

DONATE_KEYBOARD = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(
            text="\U0001f4b3 Донат картой",
            url=settings.tribute_donate_url,
        ),
        InlineKeyboardButton(
            text="\u20bf Донат криптой",
            url=settings.oxapay_donate_url,
        ),
    ]
])
