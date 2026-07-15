from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from random import Random

from adops_copilot.core.schemas import CampaignRow


@dataclass(frozen=True)
class CampaignBlueprint:
    platform: str
    campaign: str
    angle: str
    funnel: str
    roas_target: float
    ctr_base: float
    cvr_base: float
    base_spend: float
    scenario: str


DEMO_DATASET_NAME = "Performance Marketing Demo Account"
DEMO_SOURCE = "seeded-performance-marketing-demo"


CAMPAIGNS = [
    CampaignBlueprint("Meta", "Scale - AI Resume Builder", "Career anxiety", "Lead magnet", 2.15, 0.038, 0.066, 150, "fatigue"),
    CampaignBlueprint("Meta", "Test - Fitness Quiz", "Fast transformation", "Quiz", 0.62, 0.011, 0.017, 190, "waste"),
    CampaignBlueprint("Meta", "Scale - Home Solar Leads", "Lower bills", "Lead form", 2.55, 0.027, 0.053, 175, "scale"),
    CampaignBlueprint("Meta", "Retargeting - Quiz Completers", "Social proof", "Retargeting", 3.2, 0.034, 0.118, 95, "scale"),
    CampaignBlueprint("Meta", "Broad - Sleep Supplement", "Wake up rested", "Advertorial", 1.22, 0.024, 0.026, 145, "monitor"),
    CampaignBlueprint("Google", "Search - Tax Relief", "Urgent problem", "Call funnel", 1.7, 0.064, 0.042, 220, "landing_mismatch"),
    CampaignBlueprint("Google", "PMax - Language App", "Self improvement", "Trial", 0.9, 0.019, 0.022, 165, "monitor"),
    CampaignBlueprint("Google", "Brand - Credit Builder", "Trust", "Application", 3.85, 0.082, 0.095, 120, "scale"),
    CampaignBlueprint("Google", "Competitor - CRM Migration", "Switching pain", "Demo booking", 1.05, 0.035, 0.018, 155, "cpc_pressure"),
    CampaignBlueprint("TikTok", "UGC - Skin Care Trial", "Before after", "Trial", 1.36, 0.044, 0.032, 130, "fatigue"),
    CampaignBlueprint("TikTok", "Spark - Budget Meal Plan", "Save money", "Subscription", 2.25, 0.051, 0.038, 115, "scale"),
    CampaignBlueprint("TikTok", "Creator - Language Challenge", "Gamified learning", "Trial", 0.78, 0.033, 0.014, 140, "weak_offer"),
    CampaignBlueprint("Taboola", "Native - Retirement Guide", "Curiosity", "Long-form advertorial", 0.58, 0.009, 0.011, 135, "waste"),
    CampaignBlueprint("Taboola", "Native - Diabetes Checklist", "Health warning", "Lead magnet", 1.48, 0.017, 0.031, 105, "monitor"),
    CampaignBlueprint("Taboola", "Native - Mortgage Refi", "Rate drop", "Calculator", 2.05, 0.015, 0.044, 110, "scale"),
    CampaignBlueprint("YouTube", "Shorts - Coding Bootcamp", "Career switch", "Webinar", 1.72, 0.029, 0.036, 125, "fatigue"),
    CampaignBlueprint("YouTube", "In-stream - AI Design Tool", "Speed", "Free trial", 2.42, 0.021, 0.049, 155, "scale"),
    CampaignBlueprint("LinkedIn", "Lead Gen - B2B Security", "Risk reduction", "Demo booking", 1.33, 0.014, 0.041, 180, "expensive_but_quality"),
]


COUNTRIES = ["US", "CA", "GB", "AU"]
DEVICES = ["Mobile", "Desktop", "Tablet"]


def generate_demo_rows(days: int = 60) -> list[CampaignRow]:
    rng = Random(20260704)
    start = date.today() - timedelta(days=days - 1)
    rows: list[CampaignRow] = []
    for day_index in range(days):
        current = start + timedelta(days=day_index)
        weekday_factor = 0.86 if current.weekday() >= 5 else 1.0
        for campaign_index, blueprint in enumerate(CAMPAIGNS):
            for ad_variant in range(1, 5):
                country = COUNTRIES[(campaign_index + ad_variant + day_index) % len(COUNTRIES)]
                device = DEVICES[(ad_variant + day_index) % len(DEVICES)]
                day_progress = day_index / max(days - 1, 1)
                spend = blueprint.base_spend * weekday_factor * rng.uniform(0.74, 1.34)
                ctr_factor = 1.0
                cvr_factor = 1.0
                roas_factor = rng.uniform(0.78, 1.24)

                if blueprint.scenario == "fatigue" and day_progress > 0.58 and ad_variant in {1, 2}:
                    ctr_factor *= 0.48
                    cvr_factor *= 0.78
                    roas_factor *= 0.72
                if blueprint.scenario == "waste":
                    spend *= 1.35
                    ctr_factor *= 0.74
                    cvr_factor *= 0.7
                    roas_factor *= 0.72
                if blueprint.scenario == "landing_mismatch" and ad_variant == 2:
                    ctr_factor *= 1.45
                    cvr_factor *= 0.42
                    roas_factor *= 0.64
                if blueprint.scenario == "scale" and day_progress > 0.35:
                    spend *= 1.12
                    roas_factor *= 1.08
                if blueprint.scenario == "cpc_pressure":
                    spend *= 1.25
                    ctr_factor *= 0.82
                if blueprint.scenario == "weak_offer":
                    cvr_factor *= 0.58
                    roas_factor *= 0.68
                if blueprint.scenario == "expensive_but_quality":
                    spend *= 1.28
                    cvr_factor *= 1.16

                if country == "US":
                    roas_factor *= 1.08
                if device == "Desktop" and blueprint.platform in {"Google", "LinkedIn"}:
                    cvr_factor *= 1.12
                if device == "Mobile" and blueprint.platform in {"TikTok", "Meta"}:
                    ctr_factor *= 1.1

                impressions = int(spend / rng.uniform(7.5, 28) * 1000)
                ctr = max(0.002, blueprint.ctr_base * ctr_factor * rng.uniform(0.74, 1.28))
                clicks = max(1, int(impressions * ctr))
                cvr = max(0.001, blueprint.cvr_base * cvr_factor * rng.uniform(0.7, 1.3))
                conversions = round(clicks * cvr, 2)
                revenue = round(spend * blueprint.roas_target * roas_factor, 2)
                creative_style = ["Founder story", "Problem/Solution", "UGC Proof", "Numbers Hook"][ad_variant - 1]
                rows.append(
                    CampaignRow(
                        date=current,
                        platform=blueprint.platform,
                        account=DEMO_DATASET_NAME,
                        campaign=blueprint.campaign,
                        adset=f"{blueprint.angle} - {country} - {device}",
                        ad=f"{creative_style} Ad {ad_variant}",
                        creative=f"{blueprint.angle} / {creative_style}",
                        angle=blueprint.angle,
                        spend=round(spend, 2),
                        impressions=impressions,
                        clicks=clicks,
                        conversions=conversions,
                        revenue=round(revenue, 2),
                        landing_page=f"https://example.com/{blueprint.funnel.lower().replace(' ', '-')}/{blueprint.campaign.lower().replace(' ', '-').replace('---', '-')}",
                        country=country,
                        device=device,
                    )
                )
    return rows
