from __future__ import annotations

# --- Admin commands ---

START_TEXT = (
    "\U0001f6e1 <b>Donation Bot</b>\n"
    "\n"
    "Управление донатами из Tribute и OxaPay.\n"
    "\n"
    "\U0001f4cb <b>Команды:</b>\n"
    "\n"
    "/stats \u2014 Статистика донатов\n"
    "/donors \u2014 Донатеры и ачивки\n"
    "/donate \u2014 Кнопки для доната\n"
)

DONATE_TEXT = (
    "\U0001f4e3 <b>Поддержите разработку!</b>\n"
    "\n"
    "Ваш донат помогает развивать проект и делать его лучше.\n"
    "Выберите удобный способ \U0001f447"
)

NO_DONORS_TEXT = "\U0001f6ab Донатеров пока нет."

# --- Channel donation messages ---

NEW_DONATION_TITLE = "\U0001f4e3 <b>Новый донат на разработку!</b>"
NEW_CRYPTO_DONATION_TITLE = "\U0001f4e3 <b>Новый крипто-донат на разработку!</b>"

# --- Formatter templates ---

DONOR_AMOUNT_LINE = "\U0001f4b5 {donor} занёс <b>{amount}</b>"
ANON_AMOUNT_LINE = "\U0001f4b5 Занесено <b>{amount}</b>"
ACHIEVEMENT_LINE = "{emoji} Ачивка: <b>{achievement}</b>"
MESSAGE_LINE = "\U0001f4ac <i>{message}</i>"
ANONYMOUS_NAME = "Аноним"

# --- Stats ---

STATS_TITLE = "\U0001f4ca <b>Статистика донатов</b>"
STATS_TOTAL = "\U0001f4e6 Всего: <b>{count}</b>"
STATS_TRIBUTE = "\U0001f4b3 Tribute: <b>{count}</b>"
STATS_CRYPTO = "\u20bf Крипто: <b>{count}</b>"
STATS_RUB = "\U0001f4b0 RUB: <b>{amount} \u20bd</b>"
STATS_USD = "\U0001f4b5 USD: <b>${amount}</b>"

DONORS_TITLE = "\U0001f465 <b>Донатеры и ачивки</b>"
TOP_DONORS_TITLE = "\U0001f3c6 <b>Топ донатеров:</b>"
NO_ACHIEVEMENT = "\u2014"
NO_ACHIEVEMENT_EMOJI = "\u2796"

# --- Achievements ---

ACHIEVEMENT_TIERS: list[tuple[int, str, str]] = [
    (100_000, "Легенда", "\U0001f451"),    # 👑
    (50_000, "Инвестор", "\U0001f48e"),    # 💎
    (30_000, "Спонсор", "\U0001f3c6"),     # 🏆
    (10_000, "Герой", "\u26a1"),           # ⚡
    (5_000, "Помощник", "\u2b50"),         # ⭐
    (100, "Новичок", "\U0001f44b"),        # 👋
]
