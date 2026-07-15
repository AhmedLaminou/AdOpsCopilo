from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class CampaignRow(BaseModel):
    date: date
    platform: str = "Unknown"
    account: str = "Default"
    campaign: str
    adset: str = "Default"
    ad: str = "Unknown"
    creative: str = "Unknown"
    angle: str = "Unknown"
    spend: float = 0
    impressions: int = 0
    clicks: int = 0
    conversions: float = 0
    revenue: float = 0
    landing_page: str | None = None
    country: str | None = None
    device: str | None = None
    raw_json: dict[str, Any] = Field(default_factory=dict)


class Dataset(BaseModel):
    id: int
    name: str
    source_filename: str | None = None
    created_at: datetime
    row_count: int = 0
    notes: str | None = None


class MetricSummary(BaseModel):
    spend: float = 0
    revenue: float = 0
    profit: float = 0
    impressions: int = 0
    clicks: int = 0
    conversions: float = 0
    ctr: float = 0
    cpc: float = 0
    cpm: float = 0
    cvr: float = 0
    cpa: float = 0
    roas: float = 0
    aov: float = 0


class AggregatedMetric(MetricSummary):
    key: str
    platform: str | None = None
    campaign: str | None = None
    adset: str | None = None
    ad: str | None = None
    creative: str | None = None
    angle: str | None = None
    date: str | None = None
    landing_page: str | None = None
    fatigue_score: float | None = None
    status: str | None = None


ActionType = Literal[
    "pause_campaign",
    "pause_ad",
    "reduce_budget",
    "increase_budget",
    "refresh_creative",
    "test_new_angle",
    "improve_landing_page",
    "investigate_tracking",
    "adjust_pacing",
]


class ActionCard(BaseModel):
    id: int | None = None
    dataset_id: int
    action_type: ActionType
    title: str
    target_type: str
    target_name: str
    platform: str | None = None
    severity: Literal["low", "medium", "high"] = "medium"
    confidence: float = 0.7
    reason: str
    evidence: dict[str, Any] = Field(default_factory=dict)
    suggested_next_step: str
    expected_impact: str | None = None
    estimated_impact: float | None = None
    priority: int = 3
    risk: str | None = None
    effort: Literal["low", "medium", "high"] = "medium"
    status: Literal["open", "accepted", "dismissed", "exported"] = "open"
    created_at: datetime | None = None


class GeneratedAsset(BaseModel):
    id: int | None = None
    dataset_id: int
    source_action_id: int | None = None
    asset_type: str
    prompt: str
    content: str
    created_at: datetime | None = None


class GenerateRequest(BaseModel):
    campaign: str | None = None
    angle: str | None = None
    product: str = "the promoted offer"
    audience: str = "performance marketing audience"
    tone: str = "direct response"
    notes: str | None = None
