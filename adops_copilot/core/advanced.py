from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from adops_copilot.core.metrics import aggregate, safe_div, summarize_rows
from adops_copilot.core.recommendations import action_plan_markdown, generate_actions
from adops_copilot.core.schemas import ActionCard


def landing_page_mismatches(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for page in aggregate(rows, "landing_page"):
        if page.clicks >= 120 and page.ctr >= 1.8 and page.cvr < 1.25:
            severity = "high" if page.spend >= 500 and page.cvr < 0.9 else "medium"
            results.append(
                {
                    "landing_page": page.key,
                    "platform": page.platform,
                    "campaign": page.campaign,
                    "metrics": page.model_dump(),
                    "severity": severity,
                    "diagnosis": f"Traffic is interested ({page.ctr:.2f}% CTR) but the page converts poorly ({page.cvr:.2f}% CVR).",
                    "next_step": "Rewrite the hero promise to mirror the ad angle, add proof above the fold, and reduce form friction.",
                    "estimated_revenue_lift": round(page.clicks * 0.01 * page.aov, 2),
                }
            )
    return sorted(results, key=lambda item: (item["severity"] == "high", item["metrics"]["spend"]), reverse=True)


def detect_anomalies(rows: list[dict[str, Any]], window_days: int = 7) -> list[dict[str, Any]]:
    parsed = [(row, _parse_date(row.get("date"))) for row in rows]
    dates = [item[1] for item in parsed if item[1]]
    if not dates:
        return []
    last_day = max(dates)
    recent_start = last_day - timedelta(days=window_days - 1)
    prior_start = recent_start - timedelta(days=window_days)

    anomalies: list[dict[str, Any]] = []
    for campaign in {str(row.get("campaign") or "Unknown") for row in rows}:
        campaign_rows = [(row, dt) for row, dt in parsed if row.get("campaign") == campaign and dt]
        recent = [row for row, dt in campaign_rows if recent_start <= dt <= last_day]
        prior = [row for row, dt in campaign_rows if prior_start <= dt < recent_start]
        if len(recent) < 3 or len(prior) < 3:
            continue
        recent_summary = summarize_rows(recent)
        prior_summary = summarize_rows(prior)
        checks = [
            ("spend_spike", "Spend pacing spike", safe_div(recent_summary.spend - prior_summary.spend, prior_summary.spend), 0.35),
            ("roas_drop", "ROAS dropped", safe_div(prior_summary.roas - recent_summary.roas, prior_summary.roas), 0.25),
            ("cpa_spike", "CPA increased", safe_div(recent_summary.cpa - prior_summary.cpa, prior_summary.cpa), 0.3),
            ("ctr_drop", "CTR dropped", safe_div(prior_summary.ctr - recent_summary.ctr, prior_summary.ctr), 0.25),
        ]
        for kind, title, change, threshold in checks:
            if change >= threshold:
                anomalies.append(
                    {
                        "kind": kind,
                        "title": title,
                        "campaign": campaign,
                        "platform": recent[0].get("platform"),
                        "severity": "high" if change >= threshold * 1.8 else "medium",
                        "change": round(change * 100, 1),
                        "recent": recent_summary.model_dump(),
                        "previous": prior_summary.model_dump(),
                        "recommendation": _anomaly_recommendation(kind),
                    }
                )
    return sorted(anomalies, key=lambda item: (item["severity"] == "high", item["change"]), reverse=True)[:30]


def budget_plan(rows: list[dict[str, Any]]) -> dict[str, Any]:
    campaigns = aggregate(rows, "campaign")
    scale = [campaign for campaign in campaigns if campaign.roas >= 2.0 and campaign.conversions >= 8]
    cut = [campaign for campaign in campaigns if campaign.roas < 0.85 and campaign.spend >= 250]
    protect = [campaign for campaign in campaigns if campaign not in scale and campaign not in cut]
    cut_budget = round(sum(campaign.spend * 0.35 for campaign in cut), 2)
    scale_budget = round(sum(campaign.spend * 0.18 for campaign in scale), 2)
    reallocated = min(cut_budget, scale_budget)
    return {
        "cut_budget": cut_budget,
        "scale_budget": scale_budget,
        "reallocated_budget": round(reallocated, 2),
        "scale": [campaign.model_dump() for campaign in scale[:8]],
        "cut": [campaign.model_dump() for campaign in cut[:8]],
        "protect": [campaign.model_dump() for campaign in protect[:8]],
    }


def executive_report(dataset_name: str, rows: list[dict[str, Any]], actions: list[ActionCard] | None = None) -> str:
    summary = summarize_rows(rows)
    campaigns = aggregate(rows, "campaign")
    actions = actions or generate_actions(0, rows)
    anomalies = detect_anomalies(rows)[:8]
    mismatches = landing_page_mismatches(rows)[:8]
    plan = budget_plan(rows)
    lines = [
        f"# Executive Media Buying Report: {dataset_name}",
        "",
        "## Account Snapshot",
        "",
        f"- Spend: ${summary.spend:,.0f}",
        f"- Revenue: ${summary.revenue:,.0f}",
        f"- Profit: ${summary.profit:,.0f}",
        f"- ROAS: {summary.roas:.2f}x",
        f"- CPA: ${summary.cpa:,.2f}",
        f"- CTR: {summary.ctr:.2f}%",
        "",
        "## Recommended Budget Movement",
        "",
        f"- Cut or hold: ${plan['cut_budget']:,.0f}",
        f"- Scale candidates: ${plan['scale_budget']:,.0f}",
        f"- Immediate reallocation opportunity: ${plan['reallocated_budget']:,.0f}",
        "",
        "## Top Campaigns To Scale",
        "",
    ]
    for campaign in sorted(campaigns, key=lambda item: item.roas, reverse=True)[:5]:
        lines.append(f"- **{campaign.key}**: {campaign.roas:.2f}x ROAS, ${campaign.spend:,.0f} spend, {campaign.conversions:.0f} conversions")
    lines.extend(["", "## Biggest Waste", ""])
    for campaign in sorted(campaigns, key=lambda item: item.roas)[:5]:
        lines.append(f"- **{campaign.key}**: {campaign.roas:.2f}x ROAS, ${campaign.spend:,.0f} spend, ${campaign.cpa:,.2f} CPA")
    if anomalies:
        lines.extend(["", "## Pacing And Anomaly Alerts", ""])
        for anomaly in anomalies:
            lines.append(f"- **{anomaly['campaign']}**: {anomaly['title']} by {anomaly['change']}%. {anomaly['recommendation']}")
    if mismatches:
        lines.extend(["", "## Landing Page Mismatches", ""])
        for mismatch in mismatches:
            metrics = mismatch["metrics"]
            lines.append(f"- **{mismatch['landing_page']}**: {metrics['ctr']:.2f}% CTR but {metrics['cvr']:.2f}% CVR. {mismatch['next_step']}")
    lines.extend(["", action_plan_markdown(actions)])
    return "\n".join(lines)


CSV_TEMPLATES = {
    "generic": "date,platform,account,campaign,adset,ad,creative,angle,spend,impressions,clicks,conversions,revenue,landing_page,country,device\n2026-06-01,Meta,Demo Account,Prospecting - Offer A,Audience 1,Ad 1,UGC Hook,Problem aware,100,10000,350,14,420,https://example.com/a,US,Mobile\n",
    "meta": "Reporting starts,Platform,Account name,Campaign name,Ad set name,Ad name,Creative name,Amount spent,Impressions,Link clicks,Purchases,Purchase value,Landing page,Country,Device\n2026-06-01,Meta,Demo Account,Prospecting - Offer A,Broad US,UGC Ad 1,Founder Story,100,10000,350,14,420,https://example.com/a,US,Mobile\n",
    "google": "Date,Platform,Account,Campaign,Ad group,Ad,Final URL,Cost,Impressions,Clicks,Conversions,Conversion value,Country,Device\n2026-06-01,Google,Demo Account,Search - Offer A,Core Keywords,RSA 1,https://example.com/a,100,10000,350,14,420,US,Desktop\n",
    "tiktok": "Date,Platform,Account,Campaign,Ad group name,Ad name,Creative,Cost,Impressions,Clicks,Conversions,Revenue,URL,Country,Device\n2026-06-01,TikTok,Demo Account,UGC - Offer A,Interest Stack,Video 1,Creator Proof,100,10000,350,14,420,https://example.com/a,US,Mobile\n",
    "taboola": "Date,Platform,Account,Campaign,Ad,Creative,Spend,Impressions,Clicks,Conversions,Revenue,Landing Page,Country,Device\n2026-06-01,Taboola,Demo Account,Native - Offer A,Headline 1,Curiosity Hook,100,10000,350,14,420,https://example.com/a,US,Mobile\n",
}


def _parse_date(value: Any) -> date | None:
    try:
        return datetime.fromisoformat(str(value)).date()
    except ValueError:
        return None


def _anomaly_recommendation(kind: str) -> str:
    return {
        "spend_spike": "Check whether the spike is intentional; cap spend if ROAS did not improve with volume.",
        "roas_drop": "Inspect the last creative, landing page, and audience changes before adding more budget.",
        "cpa_spike": "Hold scale and refresh creative or tighten audience targeting.",
        "ctr_drop": "Treat this as early creative fatigue and launch fresh hooks.",
    }.get(kind, "Review this campaign before making budget changes.")
