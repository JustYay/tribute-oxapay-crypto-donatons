import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from bot.config import settings
from bot.db import get_stats, get_donors_with_achievements
from bot.formatter import format_stats, format_donors_list
from bot.buttons import DONATE_KEYBOARD
from bot.texts import START_TEXT, DONATE_TEXT

logger = logging.getLogger(__name__)

router = Router()
router.message.filter(F.from_user.id == settings.admin_id)


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(START_TEXT, parse_mode="HTML")


@router.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    stats = await get_stats()
    text = format_stats(stats)
    await message.answer(text, parse_mode="HTML")


@router.message(Command("donors"))
async def cmd_donors(message: Message) -> None:
    donors = await get_donors_with_achievements()
    text = format_donors_list(donors)
    await message.answer(text, parse_mode="HTML")


@router.message(Command("donate"))
async def cmd_donate(message: Message) -> None:
    await message.answer(
        DONATE_TEXT,
        parse_mode="HTML",
        reply_markup=DONATE_KEYBOARD,
    )
