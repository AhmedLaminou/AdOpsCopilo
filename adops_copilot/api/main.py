from __future__ import annotations

import json

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from adops_copilot import __version__
from adops_copilot.core.advanced import (
    CSV_TEMPLATES,
    budget_plan,
    detect_anomalies,
    executive_report,
    landing_page_mismatches,
)
from adops_copilot.core.ai import generate_asset
from adops_copilot.core.metrics import aggregate, aggregate_by_date, creative_fatigue, parse_csv, preview_csv, summarize_rows
from adops_copilot.core.recommendations import action_plan_markdown, generate_actions
from adops_copilot.core.sample_data import DEMO_DATASET_NAME, DEMO_SOURCE, generate_demo_rows
from adops_copilot.core.schemas import GeneratedAsset, GenerateRequest
from adops_copilot.storage import db


app = FastAPI(title="AdOps Copilot API", version=__version__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StatusUpdate(BaseModel):
    status: str


@app.on_event("startup")
def on_startup() -> None:
    db.init_db()
    ensure_demo_dataset()


@app.get("/health")
def health() -> dict:
    return {"ok": True, "version": __version__}


@app.post("/sample/load")
def load_sample_dataset() -> dict:
    dataset = ensure_demo_dataset(force_new=False)
    return {"dataset": dataset}


@app.post("/sample/reset")
def reset_sample_dataset() -> dict:
    dataset = ensure_demo_dataset(force_new=True)
    actions = db.replace_actions(dataset.id, generate_actions(dataset.id, db.get_rows(dataset.id)))
    return {"dataset": dataset, "actions": actions}


@app.post("/datasets/preview")
async def preview_dataset(file: UploadFile = File(...)) -> dict:
    try:
        content = await file.read()
        return preview_csv(content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/datasets/upload")
async def upload_dataset(file: UploadFile = File(...), mapping_json: str | None = Form(None)) -> dict:
    try:
        content = await file.read()
        mapping = json.loads(mapping_json) if mapping_json else None
        rows, mapping = parse_csv(content, filename=file.filename or "upload.csv", mapping=mapping)
        dataset = db.create_dataset(file.filename or "Uploaded dataset", rows, source_filename=file.filename)
        return {"dataset": dataset, "mapping": mapping}
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/templates/csv")
def csv_templates() -> dict:
    return {"templates": sorted(CSV_TEMPLATES)}


@app.get("/templates/csv/{platform}", response_class=PlainTextResponse)
def csv_template(platform: str) -> str:
    template = CSV_TEMPLATES.get(platform.lower())
    if not template:
        raise HTTPException(status_code=404, detail=f"Unknown template {platform}")
    return template


@app.get("/datasets")
def datasets() -> dict:
    return {"datasets": db.list_datasets()}


@app.get("/mcp/tools")
def mcp_tools() -> dict:
    return {"tools": MCP_TOOL_CATALOG}


@app.get("/datasets/{dataset_id}")
def dataset_detail(dataset_id: int) -> dict:
    try:
        dataset = db.get_dataset(dataset_id)
        return {"dataset": dataset}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/datasets/{dataset_id}/profile")
def data_profile(dataset_id: int) -> dict:
    _rows_or_404(dataset_id)
    return {"profile": db.get_data_profile(dataset_id)}


@app.get("/datasets/{dataset_id}/overview")
def overview(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    campaign_metrics = aggregate(rows, "campaign")
    creative_metrics = creative_fatigue(rows)
    return {
        "summary": summarize_rows(rows),
        "trend": aggregate_by_date(rows),
        "platforms": aggregate(rows, "platform"),
        "top_campaigns": sorted(campaign_metrics, key=lambda item: item.roas, reverse=True)[:5],
        "waste_campaigns": sorted(campaign_metrics, key=lambda item: item.roas)[:5],
        "fatigued_creatives": creative_metrics[:5],
    }


@app.get("/datasets/{dataset_id}/campaigns")
def campaigns(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return {"campaigns": aggregate(rows, "campaign")}


@app.get("/datasets/{dataset_id}/creatives")
def creatives(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return {"creatives": creative_fatigue(rows)}


@app.get("/datasets/{dataset_id}/segments")
def segments(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return {
        "angles": aggregate(rows, "angle"),
        "adsets": aggregate(rows, "adset"),
        "landing_pages": aggregate(rows, "landing_page"),
        "countries": aggregate(rows, "country"),
        "devices": aggregate(rows, "device"),
    }


@app.get("/datasets/{dataset_id}/landing-pages/mismatches")
def landing_pages(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return {"mismatches": landing_page_mismatches(rows)}


@app.get("/datasets/{dataset_id}/anomalies")
def anomalies(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return {"anomalies": detect_anomalies(rows)}


@app.get("/datasets/{dataset_id}/budget-plan")
def budget(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    return budget_plan(rows)


@app.get("/datasets/{dataset_id}/insights")
def insights(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    campaign_metrics = aggregate(rows, "campaign")
    creative_metrics = creative_fatigue(rows)
    actions = db.list_actions(dataset_id) or db.replace_actions(dataset_id, generate_actions(dataset_id, rows))
    return {
        "profile": db.get_data_profile(dataset_id),
        "best_campaign": max(campaign_metrics, key=lambda item: item.roas, default=None),
        "largest_waste": min(campaign_metrics, key=lambda item: item.roas, default=None),
        "highest_spend": max(campaign_metrics, key=lambda item: item.spend, default=None),
        "most_fatigued": creative_metrics[0] if creative_metrics else None,
        "urgent_actions": [action for action in actions if action.severity == "high"][:5],
    }


@app.post("/datasets/{dataset_id}/analyze")
def analyze(dataset_id: int) -> dict:
    rows = _rows_or_404(dataset_id)
    actions = generate_actions(dataset_id, rows)
    return {"actions": db.replace_actions(dataset_id, actions)}


@app.get("/datasets/{dataset_id}/actions")
def actions(dataset_id: int) -> dict:
    _rows_or_404(dataset_id)
    existing = db.list_actions(dataset_id)
    if not existing:
        existing = db.replace_actions(dataset_id, generate_actions(dataset_id, db.get_rows(dataset_id)))
    return {"actions": existing}


@app.patch("/actions/{action_id}")
def update_action(action_id: int, update: StatusUpdate) -> dict:
    try:
        return {"action": db.update_action_status(action_id, update.status)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/datasets/{dataset_id}/generate/{asset_type}")
def generate(dataset_id: int, asset_type: str, request: GenerateRequest) -> dict:
    rows = _rows_or_404(dataset_id)
    if asset_type not in {"hooks", "video_scripts", "landing_page", "creative_brief"}:
        raise HTTPException(status_code=400, detail="asset_type must be hooks, video_scripts, landing_page, or creative_brief")
    content = generate_asset(asset_type, rows, request)
    asset = db.save_asset(
        GeneratedAsset(
            dataset_id=dataset_id,
            asset_type=asset_type,
            prompt=request.model_dump_json(),
            content=content,
        )
    )
    return {"asset": asset}


@app.get("/datasets/{dataset_id}/export/action-plan.md", response_class=PlainTextResponse)
def export_action_plan(dataset_id: int) -> str:
    _rows_or_404(dataset_id)
    actions = db.list_actions(dataset_id)
    if not actions:
        actions = db.replace_actions(dataset_id, generate_actions(dataset_id, db.get_rows(dataset_id)))
    return action_plan_markdown(actions)


@app.get("/datasets/{dataset_id}/export/executive-report.md", response_class=PlainTextResponse)
def export_executive_report(dataset_id: int) -> str:
    dataset = db.get_dataset(dataset_id)
    rows = _rows_or_404(dataset_id)
    actions = db.list_actions(dataset_id) or db.replace_actions(dataset_id, generate_actions(dataset_id, rows))
    return executive_report(dataset.name, rows, actions)


def _rows_or_404(dataset_id: int) -> list[dict]:
    try:
        db.get_dataset(dataset_id)
        rows = db.get_rows(dataset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if not rows:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} has no rows")
    return rows


def ensure_demo_dataset(force_new: bool = False):
    if not force_new:
        existing = db.get_dataset_by_name(DEMO_DATASET_NAME)
        if existing:
            return existing
    dataset = db.create_dataset(
        DEMO_DATASET_NAME,
        generate_demo_rows(),
        source_filename=DEMO_SOURCE,
        notes="Seeded performance marketing data with winners, waste, fatigue, landing-page mismatch, CPC pressure, and scaling scenarios.",
    )
    db.replace_actions(dataset.id, generate_actions(dataset.id, db.get_rows(dataset.id)))
    return dataset


MCP_TOOL_CATALOG = [
    {
        "name": "list_mcp_tools",
        "category": "System",
        "description": "List the AdOps Copilot MCP tools and what each one does.",
        "example": "Show me all available AdOps Copilot tools.",
    },
    {
        "name": "load_demo_dataset",
        "category": "Data",
        "description": "Create a seeded fake performance marketing dataset in SQLite.",
        "example": "Load demo data before analysis.",
    },
    {
        "name": "list_datasets",
        "category": "Data",
        "description": "List imported or generated datasets.",
        "example": "Which datasets can I analyze?",
    },
    {
        "name": "import_campaign_csv",
        "category": "Data",
        "description": "Import a local CSV export from Meta, Google, TikTok, Taboola, or another ad platform.",
        "example": "Import C:\\exports\\meta_june.csv.",
    },
    {
        "name": "summarize_account_performance",
        "category": "Analytics",
        "description": "Calculate spend, revenue, profit, ROAS, CPA, CTR, CVR, and related KPIs.",
        "example": "Summarize the current ad account.",
    },
    {
        "name": "analyze_campaign_performance",
        "category": "Analytics",
        "description": "Return campaign-level performance sorted by spend.",
        "example": "Show all campaigns and their ROAS.",
    },
    {
        "name": "detect_wasted_spend",
        "category": "Optimization",
        "description": "Find campaigns with meaningful spend and weak return.",
        "example": "What should I cut today?",
    },
    {
        "name": "detect_creative_fatigue",
        "category": "Creative",
        "description": "Detect creatives whose later CTR/CPA trend indicates fatigue.",
        "example": "Which creatives need refreshes?",
    },
    {
        "name": "find_scaling_opportunities",
        "category": "Optimization",
        "description": "Find campaigns with strong ROAS and enough conversion volume to scale.",
        "example": "Where should I increase budget?",
    },
    {
        "name": "recommend_budget_moves",
        "category": "Optimization",
        "description": "Generate budget increase/reduction recommendations.",
        "example": "Give me budget moves for tomorrow.",
    },
    {
        "name": "recommend_budget_plan",
        "category": "Optimization",
        "description": "Create a cut, scale, and protect budget plan from campaign performance.",
        "example": "Show me where to reallocate spend.",
    },
    {
        "name": "diagnose_landing_page_mismatches",
        "category": "Landing Page",
        "description": "Find pages where ads get clicks but fail to convert.",
        "example": "Which landing pages are wasting high-intent traffic?",
    },
    {
        "name": "detect_pacing_anomalies",
        "category": "Analytics",
        "description": "Detect recent spend spikes, CPA increases, ROAS drops, and CTR drops.",
        "example": "What changed in the last seven days?",
    },
    {
        "name": "generate_daily_action_plan",
        "category": "Planning",
        "description": "Generate a Markdown media buying action plan.",
        "example": "Create today's action plan.",
    },
    {
        "name": "generate_ad_hooks",
        "category": "Creative",
        "description": "Generate testable direct-response hooks from performance context.",
        "example": "Generate hooks from the winning angle.",
    },
    {
        "name": "generate_video_scripts",
        "category": "Creative",
        "description": "Generate short video ad scripts from performance context.",
        "example": "Write five UGC scripts for the strongest angle.",
    },
    {
        "name": "generate_landing_page_variant",
        "category": "Landing Page",
        "description": "Generate a landing page hero/copy variant from campaign signals.",
        "example": "Fix the landing page mismatch.",
    },
    {
        "name": "generate_creative_brief",
        "category": "Creative",
        "description": "Generate a structured brief with hook, visual pattern, proof, objection, and CTA.",
        "example": "Create a brief from the winning angle.",
    },
    {
        "name": "generate_executive_report",
        "category": "Planning",
        "description": "Generate a full executive media buying report.",
        "example": "Create a report I can send to the team.",
    },
    {
        "name": "export_action_plan",
        "category": "Planning",
        "description": "Export the current action plan as Markdown.",
        "example": "Export this plan for Slack.",
    },
]


def main() -> None:
    uvicorn.run("adops_copilot.api.main:app", host="127.0.0.1", port=8787, reload=True)


if __name__ == "__main__":
    main()
