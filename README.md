# AdOps Copilot

AI command center for performance marketing decisions.

AdOps Copilot imports paid-ad performance data, computes campaign metrics, detects wasted spend, creative fatigue, landing-page mismatch, pacing anomalies, and budget reallocation opportunities, then turns those signals into an executive-ready media buying action plan.

## What It Does

- Imports campaign CSV exports.
- Previews uploaded CSVs and lets users map columns before import.
- Ships CSV templates for generic, Meta, Google, TikTok, and Taboola-style exports.
- Seeds a realistic fake SQLite performance database for demos.
- Computes spend, revenue, profit, CTR, CPC, CPM, CVR, CPA, ROAS, and AOV.
- Finds wasted spend, scale opportunities, creative fatigue, landing page mismatches, pacing anomalies, and tracking issues.
- Creates prioritized action cards with estimated dollar impact, risk, effort, and next steps.
- Produces a cut/scale/protect budget plan.
- Generates executive Markdown reports and daily action-plan exports.
- Generates new ad hooks, video scripts, creative briefs, and landing page copy from performance patterns.
- Exposes core workflows through a Python MCP server.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

python -m adops_copilot.api.main
```

In another terminal:

```powershell
cd apps\web
npm install
npm run dev
```

The API runs on `http://127.0.0.1:8787`.
The React app runs on `http://127.0.0.1:5173`.

The backend automatically seeds a rich demo dataset if one is missing. The seeded SQLite data includes:

- 4,320 daily ad rows.
- 6 platforms.
- 18 campaigns.
- 216 adsets.
- 72 creatives.
- 18 landing pages.
- Built-in scenarios for winners, wasted spend, creative fatigue, weak offers, CPC pressure, and landing-page mismatch.

## MCP Server

```powershell
adops-copilot-mcp
```

Example client config:

```json
{
  "mcpServers": {
    "adops-copilot": {
      "command": "adops-copilot-mcp",
      "args": []
    }
  }
}
```

## Demo Flow

1. Start the API and frontend.
2. Click "Load demo dataset".
3. Review the overview dashboard.
4. Generate the daily action plan.
5. Open Landing and Anomalies to inspect page mismatch, pacing, and budget movement.
6. Open Report to export the executive media buying package.
7. Open AI Lab and generate hooks/scripts/creative briefs/landing page variants.
8. Run the MCP server and ask for a campaign action plan.

For a page-by-page explanation, see [HOW_TO_USE.md](HOW_TO_USE.md).

## CSV Templates

Download starter templates while the API is running:

- `http://127.0.0.1:8787/templates/csv/generic`
- `http://127.0.0.1:8787/templates/csv/meta`
- `http://127.0.0.1:8787/templates/csv/google`
- `http://127.0.0.1:8787/templates/csv/tiktok`
- `http://127.0.0.1:8787/templates/csv/taboola`

## Next Product Push

See [ROADMAP.md](ROADMAP.md) for what remains to turn this into a stronger open-source product or SaaS.
