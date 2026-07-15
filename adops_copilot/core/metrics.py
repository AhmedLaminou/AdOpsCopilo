from __future__ import annotations

import io
import csv
import re
from datetime import datetime
from typing import Any

from adops_copilot.core.schemas import AggregatedMetric, CampaignRow, MetricSummary


COLUMN_ALIASES = {
    "date": {"date", "day", "reporting starts", "start date"},
    "platform": {"platform", "source", "channel", "publisher"},
    "account": {"account", "account name", "ad account"},
    "campaign": {"campaign", "campaign name"},
    "adset": {"adset", "ad set", "ad set name", "adgroup", "ad group"},
    "ad": {"ad", "ad name"},
    "creative": {"creative", "creative name", "asset", "video", "image"},
    "angle": {"angle", "hook", "concept", "theme"},
    "spend": {"spend", "amount spent", "cost", "cost usd"},
    "impressions": {"impressions", "impr"},
    "clicks": {"clicks", "link clicks", "outbound clicks"},
    "conversions": {"conversions", "purchases", "leads", "results"},
    "revenue": {"revenue", "purchase value", "conversion value", "sales"},
    "landing_page": {"landing page", "url", "final url", "destination url"},
    "country": {"country", "geo"},
    "device": {"device", "device type", "placement device"},
}


def _clean_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(name).strip().lower()).strip()


def infer_mapping(columns: list[str]) -> dict[str, str]:
    cleaned = {_clean_name(col): col for col in columns}
    mapping: dict[str, str] = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in cleaned:
                mapping[canonical] = cleaned[alias]
                break
    return mapping


def _number(value: Any) -> float:
    if value is None or value == "":
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = re.sub(r"[$,%\s]", "", str(value))
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _text(value: Any, fallback: str) -> str:
    if value is None:
        return fallback
    text = str(value).strip()
    return text if text and text.lower() != "nan" else fallback


def preview_csv(content: bytes, limit: int = 8) -> dict[str, Any]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    fieldnames = list(reader.fieldnames or [])
    rows = [dict(row) for _, row in zip(range(limit), reader)]
    return {"columns": fieldnames, "mapping": infer_mapping(fieldnames), "rows": rows}


def parse_csv(
    content: bytes,
    filename: str = "upload.csv",
    mapping: dict[str, str] | None = None,
) -> tuple[list[CampaignRow], dict[str, str]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError(f"No CSV headers found in {filename}")
    mapping = {key: value for key, value in (mapping or infer_mapping(list(reader.fieldnames))).items() if value}
    required = {"date", "campaign", "spend"}
    missing = sorted(required - set(mapping))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    rows: list[CampaignRow] = []
    for source in reader:
        raw = dict(source)
        parsed_date = _parse_date(source.get(mapping["date"]))
        if not parsed_date:
            continue
        row = CampaignRow(
            date=parsed_date,
            platform=_text(source.get(mapping.get("platform", "")), "Unknown"),
            account=_text(source.get(mapping.get("account", "")), "Default"),
            campaign=_text(source.get(mapping["campaign"]), "Unknown campaign"),
            adset=_text(source.get(mapping.get("adset", "")), "Default"),
            ad=_text(source.get(mapping.get("ad", "")), "Unknown ad"),
            creative=_text(source.get(mapping.get("creative", "")), "Unknown creative"),
            angle=_text(source.get(mapping.get("angle", "")), "Unknown angle"),
            spend=_number(source.get(mapping.get("spend", ""))),
            impressions=int(_number(source.get(mapping.get("impressions", "")))),
            clicks=int(_number(source.get(mapping.get("clicks", "")))),
            conversions=_number(source.get(mapping.get("conversions", ""))),
            revenue=_number(source.get(mapping.get("revenue", ""))),
            landing_page=_text(source.get(mapping.get("landing_page", "")), "") or None,
            country=_text(source.get(mapping.get("country", "")), "") or None,
            device=_text(source.get(mapping.get("device", "")), "") or None,
            raw_json={str(key): str(value) for key, value in raw.items()},
        )
        rows.append(row)
    if not rows:
        raise ValueError(f"No valid dated rows found in {filename}")
    return rows, mapping


def safe_div(numerator: float, denominator: float) -> float:
    return round(numerator / denominator, 6) if denominator else 0.0


def _parse_date(value: Any):
    if value is None:
        return None
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d", "%b %d %Y", "%B %d %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def summarize_rows(rows: list[dict[str, Any]]) -> MetricSummary:
    spend = sum(float(row.get("spend") or 0) for row in rows)
    revenue = sum(float(row.get("revenue") or 0) for row in rows)
    impressions = sum(int(row.get("impressions") or 0) for row in rows)
    clicks = sum(int(row.get("clicks") or 0) for row in rows)
    conversions = sum(float(row.get("conversions") or 0) for row in rows)
    return MetricSummary(
        spend=round(spend, 2),
        revenue=round(revenue, 2),
        profit=round(revenue - spend, 2),
        impressions=impressions,
        clicks=clicks,
        conversions=round(conversions, 2),
        ctr=round(safe_div(clicks, impressions) * 100, 2),
        cpc=round(safe_div(spend, clicks), 2),
        cpm=round(safe_div(spend, impressions) * 1000, 2),
        cvr=round(safe_div(conversions, clicks) * 100, 2),
        cpa=round(safe_div(spend, conversions), 2),
        roas=round(safe_div(revenue, spend), 2),
        aov=round(safe_div(revenue, conversions), 2),
    )


def aggregate(rows: list[dict[str, Any]], by: str) -> list[AggregatedMetric]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        key = str(row.get(by) or "Unknown")
        groups.setdefault(key, []).append(row)

    metrics: list[AggregatedMetric] = []
    for key, group_rows in groups.items():
        summary = summarize_rows(group_rows)
        first = group_rows[0]
        payload = summary.model_dump()
        payload.update(
            {
                "key": key,
                "platform": first.get("platform"),
                "campaign": first.get("campaign"),
                "adset": first.get("adset"),
                "ad": first.get("ad"),
                "creative": first.get("creative"),
                "angle": first.get("angle"),
                "date": first.get("date"),
                "landing_page": first.get("landing_page"),
                "status": classify_metric(summary),
            }
        )
        metrics.append(AggregatedMetric(**payload))
    return sorted(metrics, key=lambda item: item.spend, reverse=True)


def aggregate_by_date(rows: list[dict[str, Any]]) -> list[AggregatedMetric]:
    metrics = aggregate(rows, "date")
    return sorted(metrics, key=lambda item: item.key)


def classify_metric(summary: MetricSummary) -> str:
    if summary.spend <= 0:
        return "no_spend"
    if summary.roas >= 2.0 and summary.conversions >= 5:
        return "winner"
    if summary.roas < 0.8 and summary.spend >= 150:
        return "waste"
    if summary.ctr >= 2.0 and summary.cvr < 1.0 and summary.clicks >= 100:
        return "landing_page_issue"
    if summary.ctr < 0.8 and summary.impressions >= 5000:
        return "weak_creative"
    return "monitor"


def creative_fatigue(rows: list[dict[str, Any]]) -> list[AggregatedMetric]:
    creatives = aggregate(rows, "creative")
    dated: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        dated.setdefault(str(row.get("creative") or "Unknown"), []).append(row)

    result: list[AggregatedMetric] = []
    for creative in creatives:
        group = sorted(dated.get(creative.key, []), key=lambda item: str(item.get("date")))
        if len(group) < 4:
            creative.fatigue_score = 0
        else:
            halfway = max(1, len(group) // 2)
            early = summarize_rows(group[:halfway])
            late = summarize_rows(group[halfway:])
            ctr_drop = max(0.0, safe_div(early.ctr - late.ctr, early.ctr))
            cpa_rise = max(0.0, safe_div(late.cpa - early.cpa, early.cpa)) if early.cpa else 0.0
            creative.fatigue_score = round(min(100.0, (ctr_drop * 55 + cpa_rise * 45) * 100), 1)
        result.append(creative)
    return sorted(result, key=lambda item: item.fatigue_score or 0, reverse=True)
