from __future__ import annotations

from bot.texts import ACHIEVEMENT_TIERS


def get_achievement(amount_rub: float) -> tuple[str | None, str | None]:
    """Return (achievement_name, emoji) based on donation amount in RUB."""
    for threshold, name, emoji in ACHIEVEMENT_TIERS:
        if amount_rub >= threshold:
            return name, emoji
    return None, None
