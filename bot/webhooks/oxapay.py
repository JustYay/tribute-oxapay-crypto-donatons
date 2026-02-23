import json
import logging
from datetime import datetime

from aiohttp import web

from bot.achievements import get_achievement
from bot.config import settings
from bot.db import add_donation, donation_exists
from bot.buttons import DONATE_KEYBOARD
from bot.formatter import format_crypto_donation
from bot.models import Donation

logger = logging.getLogger(__name__)


async def handle_oxapay_webhook(request: web.Request) -> web.Response:
    """Handle incoming OxaPay donation webhook."""
    body = await request.read()

    ua = request.headers.get("User-Agent", "")
    if "OxaPay" not in ua:
        logger.warning("OxaPay webhook: unknown User-Agent: %s", ua)
        return web.Response(status=403, text="Forbidden")

    try:
        data = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        logger.warning("Failed to parse OxaPay webhook")
        return web.Response(status=400, text="Bad request")

    logger.info("OxaPay webhook: %s", json.dumps(data, ensure_ascii=False, default=str))

    status = data.get("status", "")
    if status != "Paid":
        logger.info("Ignoring OxaPay status: %s", status)
        return web.Response(text="ok")

    track_id = str(data.get("track_id", ""))
    external_id = f"oxapay_{track_id}"

    if await donation_exists(external_id):
        logger.info("Duplicate OxaPay payment: %s", external_id)
        return web.Response(text="ok")

    try:
        raw_amount = float(data.get("amount") or 0)
        value = float(data.get("value") or 0)
        sent_value = float(data.get("sent_value") or 0)
    except (ValueError, TypeError):
        logger.warning("OxaPay webhook: invalid amount fields")
        return web.Response(status=400, text="Bad request")

    amount = sent_value or value or raw_amount
    if amount <= 0:
        logger.warning("OxaPay webhook: non-positive amount: %s", amount)
        return web.Response(status=400, text="Bad request")

    currency = data.get("currency", "CRYPTO").upper()

    txs = data.get("txs") or []
    try:
        rate = float(txs[0].get("rate", 0)) if txs else 0
    except (ValueError, TypeError, IndexError):
        rate = 0
    if rate and rate != 1:
        amount_usd = amount * rate
    elif currency in ("USDT", "USDC", "BUSD", "DAI"):
        amount_usd = amount
    elif rate == 1:
        amount_usd = amount
    else:
        amount_usd = None

    amount_rub_approx = (amount_usd or 0) * 90
    achievement, achievement_emoji = get_achievement(amount_rub_approx)

    donor_name = (data.get("name") or data.get("email") or "").strip()
    comment = (data.get("note") or "").strip()
    is_anonymous = not donor_name

    donation = Donation(
        source="oxapay",
        donor_name=donor_name or "Крипто-донатер",
        amount=amount,
        currency=currency,
        amount_usd=amount_usd,
        message=comment or None,
        achievement=achievement,
        achievement_emoji=achievement_emoji,
        anonymous=is_anonymous,
        external_id=external_id,
        raw_data=json.dumps(data, ensure_ascii=False, default=str),
        created_at=datetime.utcnow(),
    )

    await add_donation(donation)
    logger.info(
        "New OxaPay donation: %s %s (~$%.2f) from %s",
        amount, currency, amount_usd or 0, donor_name or "anonymous",
    )

    text = format_crypto_donation(donation)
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
        logger.exception("Failed to send OxaPay donation to channel")

    return web.Response(text="ok")
