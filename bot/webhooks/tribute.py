import hashlib
import hmac
import json
import logging
from datetime import datetime

from aiohttp import web

from bot.achievements import get_achievement
from bot.config import settings
from bot.db import add_donation, donation_exists
from bot.buttons import DONATE_KEYBOARD
from bot.formatter import format_tribute_donation
from bot.models import Donation, TributeWebhookEvent

logger = logging.getLogger(__name__)

CURRENCY_DIVISORS = {
    "rub": 100,
    "usd": 100,
    "eur": 100,
}


def verify_signature(body: bytes, signature: str) -> bool:
    """Verify Tribute webhook HMAC-SHA256 signature."""
    expected = hmac.new(
        settings.tribute_api_key.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


async def handle_tribute_webhook(request: web.Request) -> web.Response:
    """Handle incoming Tribute webhook."""
    body = await request.read()

    signature = request.headers.get("trbt-signature", "")
    if not verify_signature(body, signature):
        logger.warning("Invalid Tribute webhook signature")
        return web.Response(status=403, text="Invalid signature")

    try:
        data = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        logger.warning("Failed to parse Tribute webhook JSON")
        return web.Response(status=400, text="Bad request")

    if "test_event" in data:
        logger.info("Tribute test event received — OK")
        return web.Response(status=200, text="OK")

    try:
        event = TributeWebhookEvent(**data)
    except (ValueError, TypeError, KeyError) as exc:
        logger.warning("Failed to parse Tribute webhook: %s", exc)
        return web.Response(status=400, text="Bad request")

    if event.name not in ("new_donation", "recurrent_donation"):
        logger.info("Ignoring Tribute event: %s", event.name)
        return web.Response(status=200, text="OK")

    payload = event.payload
    external_id = f"tribute_{payload.donation_request_id}_{event.created_at}"

    if await donation_exists(external_id):
        logger.info("Duplicate Tribute donation: %s", external_id)
        return web.Response(status=200, text="OK")

    divisor = CURRENCY_DIVISORS.get(payload.currency.lower(), 1)
    amount = payload.amount / divisor

    amount_for_achievement = amount if payload.currency.lower() == "rub" else amount * 90
    achievement, achievement_emoji = get_achievement(amount_for_achievement)

    donor_name = "Аноним"
    donor_tg_id = payload.telegram_user_id
    if not payload.anonymously and donor_tg_id:
        try:
            bot = request.app["bot"]
            chat = await bot.get_chat(donor_tg_id)
            donor_name = chat.full_name or chat.username or f"User #{donor_tg_id}"
        except Exception:
            logger.warning("Could not resolve TG user %s", donor_tg_id)
            donor_name = f"User #{donor_tg_id}"

    donation = Donation(
        source="tribute",
        donor_name=donor_name,
        donor_tg_id=donor_tg_id,
        amount=amount,
        currency=payload.currency.upper(),
        message=payload.message,
        achievement=achievement,
        achievement_emoji=achievement_emoji,
        anonymous=payload.anonymously,
        external_id=external_id,
        raw_data=json.dumps(data, ensure_ascii=False),
        created_at=datetime.fromisoformat(event.created_at.rstrip("Z")),
    )

    await add_donation(donation)
    logger.info("Saved Tribute donation: %s, %s %s", donor_name, amount, payload.currency)

    text = format_tribute_donation(donation)
    try:
        bot = request.app["bot"]
        await bot.send_message(
            chat_id=settings.channel_id,
            message_thread_id=settings.donations_topic_id,
            text=text,
            parse_mode="HTML",
            reply_markup=DONATE_KEYBOARD,
        )
    except Exception:
        logger.exception("Failed to send donation message to channel")

    return web.Response(status=200, text="OK")
