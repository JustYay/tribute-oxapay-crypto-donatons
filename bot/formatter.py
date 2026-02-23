from __future__ import annotations

import html as html_mod

from bot.models import Donation
from bot.texts import (
    NEW_DONATION_TITLE,
    NEW_CRYPTO_DONATION_TITLE,
    DONOR_AMOUNT_LINE,
    ANON_AMOUNT_LINE,
    ACHIEVEMENT_LINE,
    MESSAGE_LINE,
    ANONYMOUS_NAME,
    STATS_TITLE,
    STATS_TOTAL,
    STATS_TRIBUTE,
    STATS_CRYPTO,
    STATS_RUB,
    STATS_USD,
    DONORS_TITLE,
    TOP_DONORS_TITLE,
    NO_DONORS_TEXT,
    NO_ACHIEVEMENT,
    NO_ACHIEVEMENT_EMOJI,
)


def format_tribute_donation(donation: Donation) -> str:
    """Format a Tribute donation message for the channel."""
    if donation.anonymous:
        donor_html = f"<b>{ANONYMOUS_NAME}</b>"
    elif donation.donor_tg_id:
        name = html_mod.escape(donation.donor_name)
        donor_html = f'<a href="tg://user?id={donation.donor_tg_id}"><b>{name}</b></a>'
    else:
        donor_html = f"<b>{html_mod.escape(donation.donor_name)}</b>"

    amount_str = _format_amount(donation.amount, donation.currency)
    lines = [
        NEW_DONATION_TITLE,
        "",
        DONOR_AMOUNT_LINE.format(donor=donor_html, amount=amount_str),
    ]

    if donation.achievement:
        lines.append(
            ACHIEVEMENT_LINE.format(
                emoji=donation.achievement_emoji, achievement=donation.achievement
            )
        )

    if donation.message:
        lines.extend(["", MESSAGE_LINE.format(message=html_mod.escape(donation.message))])

    return "\n".join(lines)


def format_crypto_donation(donation: Donation) -> str:
    """Format a crypto donation message for the channel."""
    amount_str = _format_amount(donation.amount, donation.currency)

    if not donation.anonymous and donation.donor_name:
        name = html_mod.escape(donation.donor_name)
        amount_line = DONOR_AMOUNT_LINE.format(
            donor=f"<b>{name}</b>", amount=amount_str
        )
    else:
        amount_line = ANON_AMOUNT_LINE.format(amount=amount_str)

    lines = [
        NEW_CRYPTO_DONATION_TITLE,
        "",
        amount_line,
    ]

    if donation.amount_usd:
        lines[-1] += f" (~${donation.amount_usd:.2f})"

    if donation.achievement:
        lines.append(
            ACHIEVEMENT_LINE.format(
                emoji=donation.achievement_emoji, achievement=donation.achievement
            )
        )

    if donation.message:
        lines.extend(["", MESSAGE_LINE.format(message=html_mod.escape(donation.message))])

    return "\n".join(lines)


def format_stats(stats: dict) -> str:
    """Format stats message for admin."""
    lines = [
        STATS_TITLE,
        "",
        STATS_TOTAL.format(count=stats["total_count"]),
        STATS_TRIBUTE.format(count=stats["tribute_count"]),
        STATS_CRYPTO.format(count=stats["crypto_count"]),
        "",
        STATS_RUB.format(amount=f"{stats['total_rub']:,.0f}"),
        STATS_USD.format(amount=f"{stats['total_usd']:,.2f}"),
    ]

    if stats["top_donors"]:
        lines.extend(["", TOP_DONORS_TITLE])
        for i, donor in enumerate(stats["top_donors"][:5], 1):
            lines.append(
                f"  {i}. {donor['name']} \u2014 "
                f"{_format_amount(donor['total'], donor['currency'])} "
                f"({donor['count']} дон.)"
            )

    return "\n".join(lines)


def format_donors_list(donors: list[dict]) -> str:
    """Format donors list with achievements."""
    if not donors:
        return NO_DONORS_TEXT

    lines = [DONORS_TITLE, ""]
    for d in donors:
        emoji = d.get("achievement_emoji") or NO_ACHIEVEMENT_EMOJI
        achievement = d.get("achievement") or NO_ACHIEVEMENT
        name = html_mod.escape(d["name"])
        lines.append(
            f"{emoji} <b>{name}</b> \u2014 {achievement} "
            f"({_format_amount(d['total'], d['currency'])}, {d['count']} дон.)"
        )

    return "\n".join(lines)


def _format_amount(amount: float, currency: str) -> str:
    """Format amount with currency."""
    currency_upper = currency.upper()
    if currency_upper == "RUB":
        return f"{amount:,.0f} \u20bd"
    if currency_upper == "USD":
        return f"${amount:,.2f}"
    if currency_upper == "EUR":
        return f"\u20ac{amount:,.2f}"
    return f"{amount:g} {currency_upper}"
