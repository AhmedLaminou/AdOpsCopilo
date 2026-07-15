from __future__ import annotations

import os

from adops_copilot.core.metrics import aggregate
from adops_copilot.core.schemas import GenerateRequest


def _context_line(rows: list[dict], request: GenerateRequest) -> str:
    campaigns = aggregate(rows, "campaign")
    if request.campaign:
        campaigns = [campaign for campaign in campaigns if campaign.key == request.campaign] or campaigns
    best = max(campaigns, key=lambda item: item.roas, default=None)
    if not best:
        return "No campaign context is available yet."
    return (
        f"Best available signal: {best.key} on {best.platform} has "
        f"{best.roas:.2f} ROAS, {best.ctr:.2f}% CTR, and {best.cpa:.2f} CPA."
    )


def generate_asset(asset_type: str, rows: list[dict], request: GenerateRequest) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            return _generate_with_openai(asset_type, rows, request, api_key)
        except Exception as exc:  # Keep the demo resilient.
            return _fallback(asset_type, rows, request, note=f"OpenAI fallback used: {exc}")
    return _fallback(asset_type, rows, request)


def _generate_with_openai(asset_type: str, rows: list[dict], request: GenerateRequest, api_key: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    context = _context_line(rows, request)
    prompt = (
        f"You are a senior direct-response media buyer. Generate {asset_type} for "
        f"{request.product}. Audience: {request.audience}. Tone: {request.tone}. "
        f"Angle: {request.angle or 'infer adjacent angles from data'}. {context} "
        "Return concise numbered recommendations that can be tested immediately."
    )
    response = client.responses.create(
        model=os.getenv("ADOPS_OPENAI_MODEL", "gpt-4.1-mini"),
        input=prompt,
    )
    return response.output_text


def _fallback(asset_type: str, rows: list[dict], request: GenerateRequest, note: str | None = None) -> str:
    context = _context_line(rows, request)
    product = request.product
    angle = request.angle or "the strongest performing angle"
    prefix = f"{note}\n\n" if note else ""

    if asset_type == "hooks":
        items = [
            f"Stop wasting budget on campaigns that cannot prove profitable intent for {product}.",
            f"The hidden reason your {angle} traffic is not converting yet.",
            f"Before you scale {product}, check this one performance signal.",
            f"What profitable buyers notice before everyone else in {angle}.",
            f"If your CPA is rising, this is the first creative test I would launch.",
            f"Turn one winning ad into five fresh angles without guessing.",
            f"The media buyer's shortcut for finding wasted spend in minutes.",
            f"Your best campaign is telling you what to build next.",
            f"Do not pause that ad until you check the landing page mismatch.",
            f"The fastest way to turn campaign data into tomorrow's tests.",
        ]
    elif asset_type == "video_scripts":
        items = [
            f"Hook: Your campaign data is already telling you what to scale. Problem: most teams look at dashboards too late. Demo: show {product} decisions from spend, ROAS, and CPA. CTA: review your action plan today.",
            f"Hook: This ad looks like a loser, but the click data says something else. Problem: high CTR and low CVR means the landing page broke the promise. CTA: test a sharper hero section.",
            f"Hook: Creative fatigue does not start when sales die. It starts when CTR slips. Show: compare early and late performance. CTA: refresh the hook before CPA spikes.",
            f"Hook: If you had five minutes to save budget today, what would you pause? Show: wasted spend ranking. CTA: cut the bottom performers and fund the winners.",
            f"Hook: One winning campaign can create your next ten tests. Show: extract angle, proof, pain point. CTA: generate adjacent hooks from the winner.",
        ]
    elif asset_type == "landing_page":
        items = [
            f"Hero headline: Turn campaign data into profitable media buying decisions.",
            f"Subheadline: {context} Use that signal to scale winners, cut waste, and launch sharper creative tests for {product}.",
            "Proof block: Built around spend, revenue, CTR, CVR, CPA, and ROAS signals.",
            "CTA: Generate my action plan.",
            "Section: What you get - wasted spend alerts, creative fatigue detection, budget recommendations, and new test ideas.",
        ]
    elif asset_type == "creative_brief":
        items = [
            f"Campaign objective: Launch a new test for {product} using the {angle} angle.",
            f"Audience: {request.audience}. Assume they are problem-aware but skeptical.",
            f"Primary hook: Show the expensive mistake the audience is already making, then reveal the faster decision path.",
            f"Visual pattern: Start with a messy dashboard or confusing report, then collapse it into one clear action queue.",
            f"Proof point: {context}",
            "Objection to handle: 'I already have dashboards.' Answer by showing the gap between seeing metrics and knowing what to do next.",
            "CTA: Review today's action plan.",
            "Variants to test: pain-led hook, proof-led hook, contrarian hook, speed hook, and mistake-avoidance hook.",
        ]
    else:
        items = [
            f"Use {context}",
            f"Prioritize the {angle} message for {product}.",
            "Create one scale test, one landing page test, and one creative refresh test.",
        ]

    return prefix + "\n".join(f"{index}. {item}" for index, item in enumerate(items, start=1))
