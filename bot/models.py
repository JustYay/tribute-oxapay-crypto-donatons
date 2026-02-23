from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class Donation(BaseModel):
    id: Optional[int] = None
    source: str  # "tribute" | "oxapay"
    donor_name: str
    donor_tg_id: Optional[int] = None
    amount: float
    currency: str
    amount_usd: Optional[float] = None
    message: Optional[str] = None
    achievement: Optional[str] = None
    achievement_emoji: Optional[str] = None
    anonymous: bool = False
    external_id: Optional[str] = None
    raw_data: Optional[str] = None
    created_at: Optional[datetime] = None


class TributeWebhookPayload(BaseModel):
    donation_request_id: int
    donation_name: Optional[str] = None
    message: Optional[str] = None
    period: str
    amount: int
    currency: str
    anonymously: bool = False
    web_app_link: Optional[str] = None
    user_id: Optional[int] = None
    telegram_user_id: Optional[int] = None


class TributeWebhookEvent(BaseModel):
    name: str
    created_at: str
    sent_at: str
    payload: TributeWebhookPayload
