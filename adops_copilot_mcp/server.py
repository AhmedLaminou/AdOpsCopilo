from __future__ import annotations

from adops_copilot.core.advanced import (
    budget_plan,
    detect_anomalies,
    executive_report,
    landing_page_mismatches,
)
from adops_copilot.core.ai import generate_asset
from adops_copilot.core.metrics import aggregate, creative_fatigue, parse_csv, summarize_rows
from adops_copilot.core.recommendations import action_plan_markdown, generate_actions
from adops_copilot.core.sample_data import DEMO_DATASET_NAME, DEMO_SOURCE, generate_demo_rows
from adops_copilot.core.schemas import GenerateRequest, GeneratedAsset
from adops_copilot.storage import db

try:
    from mcp.server.fastmcp import FastMCP
except Exception as exc:  # pragma: no cover - import error is clearer at runtime
    raise RuntimeError("Install the mcp package to run adops-copilot-mcp") from exc


mcp = FastMCP("adops-copilot")


def _ensure_dataset(dataset_id: int | None = None) -> int:
    if dataset_id is not None:
        db.get_dataset(dataset_id)
        return dataset_id
    datasets = db.list_datasets()
    if datasets:
        return datasets[0].id
    sample = db.create_dataset(DEMO_DATASET_NAME, generate_demo_rows(), source_filename=DEMO_SOURCE)
    return sample.id


@mcp.tool()
def load_demo_dataset() -> dict:
    """Create a generated demo media buying dataset and return its id."""
    dataset = db.create_dataset(DEMO_DATASET_NAME, generate_demo_rows(), source_filename=DEMO_SOURCE)
    return dataset.model_dump()


@mcp.tool()
def list_mcp_tools() -> list[dict]:
    """List the AdOps Copilot MCP tools and what each one does."""
    return [
        {"name": "load_demo_dataset", "category": "Data", "description": "Create a seeded fake performance marketing dataset in SQLite."},
        {"name": "import_campaign_csv", "category": "Data", "description": "Import a local campaign CSV file into SQLite."},
        {"name": "summarize_account_performance", "category": "Analytics", "description": "Summarize account KPIs."},
        {"name": "analyze_campaign_performance", "category": "Analytics", "description": "Return campaign-level performance."},
        {"name": "detect_wasted_spend", "category": "Optimization", "description": "Find low-return spend."},
        {"name": "detect_creative_fatigue", "category": "Creative", "description": "Find fatigued creatives."},
        {"name": "find_scaling_opportunities", "category": "Optimization", "description": "Find strong campaigns ready to scale."},
        {"name": "recommend_budget_moves", "category": "Optimization", "description": "Generate budget move recommendations."},
        {"name": "generate_daily_action_plan", "category": "Planning", "description": "Generate a Markdown action plan."},
        {"name": "generate_ad_hooks", "category": "Creative", "description": "Generate direct-response hooks."},
        {"name": "generate_video_scripts", "category": "Creative", "description": "Generate short video ad scripts."},
        {"name": "generate_landing_page_variant", "category": "Landing Page", "description": "Generate landing page copy."},
        {"name": "generate_creative_brief", "category": "Creative", "description": "Generate a structured creative brief from performance context."},
        {"name": "diagnose_landing_page_mismatches", "category": "Landing Page", "description": "Find high-CTR low-CVR landing pages."},
        {"name": "detect_pacing_anomalies", "category": "Analytics", "description": "Detect spend, CPA, CTR, and ROAS anomalies."},
        {"name": "recommend_budget_plan", "category": "Optimization", "description": "Generate a cut/scale/protect budget plan."},
        {"name": "generate_executive_report", "category": "Planning", "description": "Generate a full executive media buying report."},
        {"name": "export_action_plan", "category": "Planning", "description": "Export the current action plan."},
    ]


@mcp.tool()
def list_datasets() -> list[dict]:
    """List imported or generated datasets."""
    return [dataset.model_dump() for dataset in db.list_datasets()]


@mcp.tool()
def import_campaign_csv(path: str, name: str | None = None) -> dict:
    """Import a local campaign CSV file into SQLite."""
    with open(path, "rb") as handle:
        rows, mapping = parse_csv(handle.read(), filename=path)
    dataset = db.create_dataset(name or path, rows, source_filename=path)
    return {"dataset": dataset.model_dump(), "mapping": mapping}


@mcp.tool()
def summarize_account_performance(dataset_id: int | None = None) -> dict:
    """Summarize spend, revenue, profit, ROAS, CPA, CTR, and CVR."""
    actual_id = _ensure_dataset(dataset_id)
    rows = db.get_rows(actual_id)
    return summarize_rows(rows).model_dump()


@mcp.tool()
def analyze_campaign_performance(dataset_id: int | None = None) -> list[dict]:
    """Return campaign-level performance sorted by spend."""
    actual_id = _ensure_dataset(dataset_id)
    return [item.model_dump() for item in aggregate(db.get_rows(actual_id), "campaign")]


@mcp.tool()
def detect_wasted_spend(dataset_id: int | None = None) -> list[dict]:
    """Find campaigns with meaningful spend and weak ROAS."""
    actual_id = _ensure_dataset(dataset_id)
    campaigns = aggregate(db.get_rows(actual_id), "campaign")
    return [item.model_dump() for item in campaigns if item.spend >= 150 and item.roas < 0.85]


@mcp.tool()
def detect_creative_fatigue(dataset_id: int | None = None) -> list[dict]:
    """Detect creatives whose later CTR/CPA trend indicates fatigue."""
    actual_id = _ensure_dataset(dataset_id)
    return [item.model_dump() for item in creative_fatigue(db.get_rows(actual_id))[:10]]


@mcp.tool()
def find_scaling_opportunities(dataset_id: int | None = None) -> list[dict]:
    """Find campaigns with strong ROAS and enough conversions to scale."""
    actual_id = _ensure_dataset(dataset_id)
    campaigns = aggregate(db.get_rows(actual_id), "campaign")
    return [item.model_dump() for item in campaigns if item.roas >= 2.0 and item.conversions >= 8]


@mcp.tool()
def recommend_budget_moves(dataset_id: int | None = None) -> list[dict]:
    """Generate budget-related action cards."""
    actual_id = _ensure_dataset(dataset_id)
    actions = generate_actions(actual_id, db.get_rows(actual_id))
    budget_actions = [action for action in actions if action.action_type in {"reduce_budget", "increase_budget"}]
    return [action.model_dump() for action in budget_actions]


@mcp.tool()
def recommend_budget_plan(dataset_id: int | None = None) -> dict:
    """Generate a cut/scale/protect budget plan."""
    actual_id = _ensure_dataset(dataset_id)
    return budget_plan(db.get_rows(actual_id))


@mcp.tool()
def diagnose_landing_page_mismatches(dataset_id: int | None = None) -> list[dict]:
    """Find high-CTR low-CVR landing page mismatches."""
    actual_id = _ensure_dataset(dataset_id)
    return landing_page_mismatches(db.get_rows(actual_id))


@mcp.tool()
def detect_pacing_anomalies(dataset_id: int | None = None) -> list[dict]:
    """Detect recent spend, CPA, CTR, and ROAS anomalies."""
    actual_id = _ensure_dataset(dataset_id)
    return detect_anomalies(db.get_rows(actual_id))


@mcp.tool()
def generate_daily_action_plan(dataset_id: int | None = None) -> str:
    """Generate a Markdown daily media buying action plan."""
    actual_id = _ensure_dataset(dataset_id)
    actions = db.replace_actions(actual_id, generate_actions(actual_id, db.get_rows(actual_id)))
    return action_plan_markdown(actions)


@mcp.tool()
def generate_ad_hooks(
    dataset_id: int | None = None,
    product: str = "the promoted offer",
    audience: str = "performance marketing audience",
    angle: str | None = None,
) -> str:
    """Generate testable direct-response ad hooks from performance context."""
    actual_id = _ensure_dataset(dataset_id)
    request = GenerateRequest(product=product, audience=audience, angle=angle)
    content = generate_asset("hooks", db.get_rows(actual_id), request)
    db.save_asset(GeneratedAsset(dataset_id=actual_id, asset_type="hooks", prompt=request.model_dump_json(), content=content))
    return content


@mcp.tool()
def generate_video_scripts(
    dataset_id: int | None = None,
    product: str = "the promoted offer",
    audience: str = "performance marketing audience",
    angle: str | None = None,
) -> str:
    """Generate short video ad scripts from performance context."""
    actual_id = _ensure_dataset(dataset_id)
    request = GenerateRequest(product=product, audience=audience, angle=angle)
    content = generate_asset("video_scripts", db.get_rows(actual_id), request)
    db.save_asset(GeneratedAsset(dataset_id=actual_id, asset_type="video_scripts", prompt=request.model_dump_json(), content=content))
    return content


@mcp.tool()
def generate_creative_brief(
    dataset_id: int | None = None,
    product: str = "the promoted offer",
    audience: str = "performance marketing audience",
    angle: str | None = None,
) -> str:
    """Generate a structured creative brief from performance context."""
    actual_id = _ensure_dataset(dataset_id)
    request = GenerateRequest(product=product, audience=audience, angle=angle)
    content = generate_asset("creative_brief", db.get_rows(actual_id), request)
    db.save_asset(GeneratedAsset(dataset_id=actual_id, asset_type="creative_brief", prompt=request.model_dump_json(), content=content))
    return content


@mcp.tool()
def generate_landing_page_variant(
    dataset_id: int | None = None,
    product: str = "the promoted offer",
    audience: str = "performance marketing audience",
    angle: str | None = None,
) -> str:
    """Generate a landing page hero/copy variant from performance context."""
    actual_id = _ensure_dataset(dataset_id)
    request = GenerateRequest(product=product, audience=audience, angle=angle)
    content = generate_asset("landing_page", db.get_rows(actual_id), request)
    db.save_asset(GeneratedAsset(dataset_id=actual_id, asset_type="landing_page", prompt=request.model_dump_json(), content=content))
    return content


@mcp.tool()
def export_action_plan(dataset_id: int | None = None) -> str:
    """Export the current action plan as Markdown."""
    actual_id = _ensure_dataset(dataset_id)
    actions = db.list_actions(actual_id) or db.replace_actions(actual_id, generate_actions(actual_id, db.get_rows(actual_id)))
    return action_plan_markdown(actions)


@mcp.tool()
def generate_executive_report(dataset_id: int | None = None) -> str:
    """Generate a full executive media buying report."""
    actual_id = _ensure_dataset(dataset_id)
    dataset = db.get_dataset(actual_id)
    rows = db.get_rows(actual_id)
    actions = db.list_actions(actual_id) or db.replace_actions(actual_id, generate_actions(actual_id, rows))
    return executive_report(dataset.name, rows, actions)


def main() -> None:
    db.init_db()
    mcp.run()


if __name__ == "__main__":
    main()
