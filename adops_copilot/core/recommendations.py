from __future__ import annotations

from adops_copilot.core.metrics import aggregate, creative_fatigue, summarize_rows
from adops_copilot.core.schemas import ActionCard


def generate_actions(dataset_id: int, rows: list[dict]) -> list[ActionCard]:
    campaigns = aggregate(rows, "campaign")
    creatives = creative_fatigue(rows)
    actions: list[ActionCard] = []

    for campaign in campaigns:
        if campaign.spend >= 250 and campaign.roas < 0.85:
            actions.append(
                ActionCard(
                    dataset_id=dataset_id,
                    action_type="reduce_budget",
                    title=f"Cut wasted spend in {campaign.key}",
                    target_type="campaign",
                    target_name=campaign.key,
                    platform=campaign.platform,
                    severity="high",
                    confidence=0.86,
                    reason=f"{campaign.key} spent ${campaign.spend:,.0f} at {campaign.roas:.2f} ROAS and ${campaign.cpa:,.2f} CPA.",
                    evidence=campaign.model_dump(),
                    suggested_next_step="Reduce budget by 30-50% or pause until a new angle is ready.",
                    expected_impact="Protect budget from low-return traffic.",
                    estimated_impact=round(campaign.spend * 0.35, 2),
                    priority=1,
                    risk="If ignored, this campaign will keep absorbing budget that could fund scale candidates.",
                    effort="low",
                )
            )
        elif campaign.roas >= 2.0 and campaign.conversions >= 8:
            actions.append(
                ActionCard(
                    dataset_id=dataset_id,
                    action_type="increase_budget",
                    title=f"Scale {campaign.key}",
                    target_type="campaign",
                    target_name=campaign.key,
                    platform=campaign.platform,
                    severity="high",
                    confidence=0.82,
                    reason=f"{campaign.key} is producing {campaign.roas:.2f} ROAS with {campaign.conversions:.0f} conversions.",
                    evidence=campaign.model_dump(),
                    suggested_next_step="Increase budget 15-25% and duplicate the winning angle into a fresh test.",
                    expected_impact="Capture more profitable volume while performance is healthy.",
                    estimated_impact=round(campaign.spend * max(campaign.roas - 1, 0) * 0.18, 2),
                    priority=1,
                    risk="Scaling too aggressively can reset learning or saturate the audience.",
                    effort="medium",
                )
            )
        elif campaign.ctr >= 2.0 and campaign.cvr < 1.2 and campaign.clicks >= 100:
            actions.append(
                ActionCard(
                    dataset_id=dataset_id,
                    action_type="improve_landing_page",
                    title=f"Fix landing page mismatch for {campaign.key}",
                    target_type="campaign",
                    target_name=campaign.key,
                    platform=campaign.platform,
                    severity="medium",
                    confidence=0.74,
                    reason=f"CTR is strong at {campaign.ctr:.2f}% but CVR is only {campaign.cvr:.2f}%.",
                    evidence=campaign.model_dump(),
                    suggested_next_step="Test a landing page headline that mirrors the highest-CTR ad promise.",
                    expected_impact="Improve conversion rate without needing more traffic.",
                    estimated_impact=round(campaign.clicks * 0.01 * campaign.aov, 2),
                    priority=2,
                    risk="Leaving this mismatch unresolved wastes high-intent clicks.",
                    effort="medium",
                )
            )
        elif campaign.ctr < 0.8 and campaign.impressions >= 8000:
            actions.append(
                ActionCard(
                    dataset_id=dataset_id,
                    action_type="test_new_angle",
                    title=f"Refresh weak creative in {campaign.key}",
                    target_type="campaign",
                    target_name=campaign.key,
                    platform=campaign.platform,
                    severity="medium",
                    confidence=0.7,
                    reason=f"{campaign.key} has {campaign.impressions:,} impressions but only {campaign.ctr:.2f}% CTR.",
                    evidence=campaign.model_dump(),
                    suggested_next_step="Generate 10 new hooks around a sharper pain point and launch a small test.",
                    expected_impact="Increase qualified click volume.",
                    estimated_impact=round(campaign.spend * 0.15, 2),
                    priority=3,
                    risk="Weak click-through will continue to inflate CPC and limit learning.",
                    effort="medium",
                )
            )

    for creative in creatives[:8]:
        if (creative.fatigue_score or 0) >= 35 and creative.spend >= 120:
            actions.append(
                ActionCard(
                    dataset_id=dataset_id,
                    action_type="refresh_creative",
                    title=f"Refresh fatigued creative: {creative.key}",
                    target_type="creative",
                    target_name=creative.key,
                    platform=creative.platform,
                    severity="medium",
                    confidence=0.78,
                    reason=f"Fatigue score is {creative.fatigue_score:.1f}/100 with ${creative.spend:,.0f} spend.",
                    evidence=creative.model_dump(),
                    suggested_next_step="Keep the winning message but change the opening hook, visual pattern, and proof point.",
                    expected_impact="Recover CTR and reduce CPA drift.",
                    estimated_impact=round(creative.spend * 0.12, 2),
                    priority=2,
                    risk="Fatigue tends to compound: CTR drops first, then CPA rises.",
                    effort="medium",
                )
            )

    summary = summarize_rows(rows)
    if summary.spend > 0 and summary.conversions == 0:
        actions.append(
            ActionCard(
                dataset_id=dataset_id,
                action_type="investigate_tracking",
                title="Investigate tracking before optimizing",
                target_type="account",
                target_name="All campaigns",
                severity="high",
                confidence=0.92,
                reason="Spend exists but no conversions were recorded.",
                evidence=summary.model_dump(),
                suggested_next_step="Verify pixel/event tracking and conversion import before judging campaign quality.",
                expected_impact="Avoid false negatives caused by broken measurement.",
                estimated_impact=summary.spend,
                priority=1,
                risk="Optimizing on broken tracking can cause the team to pause real winners.",
                effort="high",
            )
        )

    return sorted(actions, key=lambda action: (-action.priority, _severity_rank(action.severity), action.confidence), reverse=True)[:24]


def _severity_rank(severity: str) -> int:
    return {"high": 3, "medium": 2, "low": 1}.get(severity, 0)


def action_plan_markdown(actions: list[ActionCard]) -> str:
    lines = ["# Daily Media Buying Action Plan", ""]
    if not actions:
        return "# Daily Media Buying Action Plan\n\nNo urgent actions found. Keep monitoring."
    total_impact = sum(action.estimated_impact or 0 for action in actions)
    lines.extend(
        [
            "## Executive Summary",
            "",
            f"- Open actions: {len(actions)}",
            f"- Estimated dollar impact under review: ${total_impact:,.0f}",
            "- Priority 1 actions should be handled before new tests are launched.",
            "",
        ]
    )
    for index, action in enumerate(actions, start=1):
        lines.extend(
            [
                f"## {index}. {action.title}",
                "",
                f"- Priority: P{action.priority}",
                f"- Type: `{action.action_type}`",
                f"- Target: {action.target_type} / {action.target_name}",
                f"- Severity: {action.severity}",
                f"- Confidence: {action.confidence:.0%}",
                f"- Estimated impact: ${action.estimated_impact or 0:,.0f}",
                f"- Effort: {action.effort}",
                f"- Reason: {action.reason}",
                f"- Risk if ignored: {action.risk or 'Performance may continue to drift.'}",
                f"- Next step: {action.suggested_next_step}",
                "",
            ]
        )
    return "\n".join(lines)
