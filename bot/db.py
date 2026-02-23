import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import aiosqlite

from bot.models import Donation

logger = logging.getLogger(__name__)

DB_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DB_DIR / "donations.db"

INIT_SQL = """
CREATE TABLE IF NOT EXISTS donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    donor_name TEXT NOT NULL,
    donor_tg_id INTEGER,
    amount REAL NOT NULL,
    currency TEXT NOT NULL,
    amount_usd REAL,
    message TEXT,
    achievement TEXT,
    achievement_emoji TEXT,
    anonymous INTEGER NOT NULL DEFAULT 0,
    external_id TEXT UNIQUE,
    raw_data TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_donations_external_id ON donations(external_id);
CREATE INDEX IF NOT EXISTS idx_donations_source ON donations(source);
"""


async def init_db() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(INIT_SQL)
        await db.commit()
    logger.info("Database initialized at %s", DB_PATH)


async def add_donation(donation: Donation) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO donations
                (source, donor_name, donor_tg_id, amount, currency, amount_usd,
                 message, achievement, achievement_emoji, anonymous, external_id, raw_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                donation.source,
                donation.donor_name,
                donation.donor_tg_id,
                donation.amount,
                donation.currency,
                donation.amount_usd,
                donation.message,
                donation.achievement,
                donation.achievement_emoji,
                int(donation.anonymous),
                donation.external_id,
                donation.raw_data,
                donation.created_at or datetime.utcnow(),
            ),
        )
        await db.commit()
        return cursor.lastrowid


async def donation_exists(external_id: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT 1 FROM donations WHERE external_id = ? LIMIT 1",
            (external_id,),
        )
        row = await cursor.fetchone()
        return row is not None


async def get_stats() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute("SELECT COUNT(*) as cnt FROM donations")
        total = (await cursor.fetchone())[0]

        cursor = await db.execute(
            "SELECT SUM(amount) as s FROM donations WHERE currency = 'RUB'"
        )
        row = await cursor.fetchone()
        total_rub = row[0] or 0

        cursor = await db.execute(
            "SELECT SUM(amount_usd) as s FROM donations WHERE amount_usd IS NOT NULL"
        )
        row = await cursor.fetchone()
        total_usd = row[0] or 0

        cursor = await db.execute(
            """
            SELECT donor_name, SUM(amount) as total, currency, COUNT(*) as cnt
            FROM donations
            WHERE anonymous = 0
            GROUP BY donor_name
            ORDER BY total DESC
            LIMIT 10
            """
        )
        top_donors = await cursor.fetchall()

        cursor = await db.execute(
            "SELECT COUNT(*) FROM donations WHERE source = 'tribute'"
        )
        tribute_count = (await cursor.fetchone())[0]

        cursor = await db.execute(
            "SELECT COUNT(*) FROM donations WHERE source = 'oxapay'"
        )
        crypto_count = (await cursor.fetchone())[0]

        return {
            "total_count": total,
            "total_rub": total_rub,
            "total_usd": total_usd,
            "tribute_count": tribute_count,
            "crypto_count": crypto_count,
            "top_donors": [
                {
                    "name": r[0],
                    "total": r[1],
                    "currency": r[2],
                    "count": r[3],
                }
                for r in top_donors
            ],
        }


async def get_donors_with_achievements() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT donor_name, achievement, achievement_emoji,
                   SUM(amount) as total, currency, COUNT(*) as cnt
            FROM donations
            WHERE anonymous = 0
            GROUP BY donor_name
            ORDER BY total DESC
            """
        )
        rows = await cursor.fetchall()
        return [
            {
                "name": r[0],
                "achievement": r[1],
                "achievement_emoji": r[2],
                "total": r[3],
                "currency": r[4],
                "count": r[5],
            }
            for r in rows
        ]
