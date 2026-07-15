# AdOps Copilot Build Plan

## Goal

Build **AdOps Copilot**, an AI-powered marketing operations tool for media buyers.

The tool ingests paid advertising performance data, analyzes campaign health, finds wasted spend, detects creative fatigue, recommends budget moves, and generates new ad angles and landing page variants. It should feel like a practical daily command center for a performance marketing team, not a generic chatbot.

The contest deadline is **July 4, 2026 at 11:59 PM ET**, so the first version should optimize for a strong working demo over broad integrations.

## Product Thesis

Performance marketers do not need another dashboard full of numbers. They need faster decisions:

- What should I pause today?
- What should I scale today?
- Which creative is fatigued?
- Which campaign is wasting spend?
- Which offer/angle deserves more testing?
- What new hooks, scripts, and landing page copy should I test next?

AdOps Copilot should turn raw campaign exports into a clear action plan.

## Recommended Stack

### Frontend

Use:

- React
- TypeScript
- Vite
- Tailwind CSS
- Recharts
- TanStack Table

Why:

- React matches your preference.
- Vite is faster and simpler than Next.js for a contest dashboard.
- Tailwind helps move quickly without spending days on CSS plumbing.
- Recharts is enough for ROAS, spend, CPA, CTR, and trend charts.
- TanStack Table handles sortable/filterable campaign tables cleanly.

Alternative:

- Next.js is useful if we need server-rendered pages, auth, or a full hosted product. For this contest, it adds ceremony without much benefit.

### Backend

Use:

- Python
- FastAPI
- Pydantic
- SQLModel or SQLAlchemy
- SQLite

Why:

- Python is natural for data analysis and MCP.
- FastAPI is fast to build and easy to document.
- SQLite is simple, local, portable, and enough for CSV-upload workflows.
- The Python standard library is enough for CSV import in the MVP and avoids native dependency issues.

Alternative data options:

- DuckDB: excellent for analytics and larger CSVs, but it is another thing to learn right now.
- PostgreSQL: better for a production SaaS, but unnecessary for the contest MVP.
- Local JSON files: fastest initially, but becomes messy once we need uploads, actions, snapshots, and history.

Recommendation: start with SQLite. If analysis gets heavy, add DuckDB later as an analytics engine, not as the core app database.

### MCP Server

Use:

- Python MCP server over stdio
- Shared analysis modules with the FastAPI backend

The MCP server should expose the same intelligence as tools, so a compatible AI client can ask questions like:

- "What campaigns should I pause?"
- "Generate new hooks for the best-performing angle."
- "Find wasted spend in this account."
- "Create a daily media buying action plan."

### AI Layer

Use:

- OpenAI API through a small provider abstraction
- Structured JSON outputs for recommendations and action cards
- A deterministic fallback for core metrics when no API key is configured

The AI should not be responsible for basic math. The backend computes metrics first; the AI interprets results, prioritizes actions, and writes copy.

## MVP Name

Recommended name:

**AdOps Copilot**

Subtitle:

**AI command center for performance marketing decisions.**

## Core Demo Story

The demo should show this flow:

1. Upload a campaign performance CSV.
2. Map columns if needed.
3. Dashboard calculates spend, revenue, ROAS, CPA, CTR, CVR, and profit.
4. Copilot identifies winners, losers, creative fatigue, and wasted spend.
5. Copilot creates an action queue:
   - Pause this creative.
   - Scale this campaign.
   - Cut spend here.
   - Test this new angle.
   - Create a landing page variant.
6. User clicks a winning campaign and generates new ad hooks, short video scripts, and landing page copy.
7. MCP demo: ask the MCP server for an action plan from the same dataset.

## MVP Features

### 1. CSV Import

Required:

- Upload CSV files.
- Preview first rows.
- Map common columns automatically.
- Let user manually confirm mappings.
- Store imported rows in SQLite.

Expected columns:

- date
- platform
- account
- campaign
- adset
- ad
- creative
- angle
- spend
- impressions
- clicks
- conversions
- revenue

Nice-to-have columns:

- landing_page
- country
- device
- purchases
- leads
- add_to_cart
- video_views

### 2. Metric Engine

Compute:

- spend
- revenue
- profit
- impressions
- clicks
- conversions
- CTR
- CPC
- CPM
- CVR
- CPA
- ROAS
- AOV

Rules:

- Avoid division by zero.
- Keep raw values and computed metrics separate.
- Aggregate by date, platform, campaign, adset, ad, creative, and angle.

### 3. Dashboard

Screens:

- Overview
- Campaigns
- Creatives
- Action Queue
- AI Lab
- MCP Tools

Overview:

- Total spend
- Revenue
- Profit
- ROAS
- CPA
- CTR
- Conversion rate
- Top winner
- Biggest waste
- Trend chart by day

Campaigns:

- Sortable table
- Platform filters
- Campaign filters
- Search
- Performance badges

Creatives:

- Creative fatigue score
- Winner/loser classification
- Hook/angle grouping
- Suggested next creative ideas

Action Queue:

- AI-generated prioritized actions
- Severity
- Estimated impact
- Confidence
- Reasoning
- Mark as accepted/dismissed/exported

AI Lab:

- Generate ad hooks
- Generate video scripts
- Generate landing page headlines
- Generate offer angles
- Explain why a campaign is losing

MCP Tools:

- Show available tools
- Example prompts
- Local MCP config snippet

### 4. Recommendation Engine

Start deterministic, then add AI explanations.

Deterministic rules:

- Flag high spend + low ROAS as wasted spend.
- Flag high impressions + falling CTR as creative fatigue.
- Flag low CPA + high ROAS as scale candidate.
- Flag high CTR + low CVR as landing page/offer mismatch.
- Flag high CPC + low CTR as weak creative or audience mismatch.
- Flag high CVR + low traffic as budget expansion candidate.

Action types:

- pause_campaign
- pause_ad
- reduce_budget
- increase_budget
- refresh_creative
- test_new_angle
- improve_landing_page
- investigate_tracking

Each action should include:

- title
- target
- platform
- reason
- metric evidence
- confidence
- suggested next step
- expected impact

### 5. AI Copy Generator

Inputs:

- product/offer description
- winning campaign or angle
- target audience
- pain points
- desired tone

Outputs:

- 10 ad hooks
- 5 short video scripts
- 5 primary text variants
- 5 headlines
- 3 landing page hero sections
- 1 full landing page copy draft

Important:

- Tie generated creative back to actual performance data.
- Example: "This angle worked because CTR is high and CPA is low. Generate adjacent angles."

### 6. MCP Server

Expose tools:

- `import_campaign_csv`
- `list_datasets`
- `summarize_account_performance`
- `analyze_campaign_performance`
- `detect_wasted_spend`
- `detect_creative_fatigue`
- `find_scaling_opportunities`
- `recommend_budget_moves`
- `generate_daily_action_plan`
- `generate_ad_hooks`
- `generate_video_scripts`
- `generate_landing_page_variant`
- `export_action_plan`

MCP architecture:

- `adops_copilot_mcp/server.py`
- `adops_copilot/core/metrics.py`
- `adops_copilot/core/recommendations.py`
- `adops_copilot/core/ai.py`
- `adops_copilot/storage/db.py`

The MCP server and FastAPI app should share the same core modules.

## Data Model

SQLite tables:

### datasets

- id
- name
- source_filename
- created_at
- row_count
- notes

### campaign_rows

- id
- dataset_id
- date
- platform
- account
- campaign
- adset
- ad
- creative
- angle
- spend
- impressions
- clicks
- conversions
- revenue
- landing_page
- country
- device
- raw_json

### action_cards

- id
- dataset_id
- action_type
- title
- target_type
- target_name
- platform
- severity
- confidence
- reason
- evidence_json
- suggested_next_step
- status
- created_at

### generated_assets

- id
- dataset_id
- source_action_id
- asset_type
- prompt
- content
- created_at

## API Endpoints

FastAPI endpoints:

- `GET /health`
- `POST /datasets/upload`
- `GET /datasets`
- `GET /datasets/{dataset_id}`
- `GET /datasets/{dataset_id}/overview`
- `GET /datasets/{dataset_id}/campaigns`
- `GET /datasets/{dataset_id}/creatives`
- `POST /datasets/{dataset_id}/analyze`
- `GET /datasets/{dataset_id}/actions`
- `PATCH /actions/{action_id}`
- `POST /datasets/{dataset_id}/generate/hooks`
- `POST /datasets/{dataset_id}/generate/video-scripts`
- `POST /datasets/{dataset_id}/generate/landing-page`
- `GET /datasets/{dataset_id}/export/action-plan.md`

## Frontend Screens

### Home / Dashboard

First screen should be the product, not a landing page.

Layout:

- Left sidebar navigation
- Top bar with dataset selector and upload button
- Main area with performance summary
- Right panel for top recommended actions

### Upload Flow

- Drag and drop CSV
- Preview rows
- Auto-detected mapping
- Confirm import
- Show import success and computed totals

### Overview

- Metric cards
- Spend/revenue/ROAS trend chart
- Platform breakdown
- Top winners and losers
- "Generate action plan" button

### Campaign Table

- Dense table for repeated use
- Sort by spend, ROAS, CPA, revenue, profit
- Row detail drawer with explanation and recommended actions

### Creative Intelligence

- Creative fatigue chart
- Best hooks/angles
- Underperforming creatives
- Generate adjacent concepts

### Action Queue

- Prioritized action cards
- Filters by severity and action type
- Export Markdown report

### AI Lab

- Select dataset/campaign/creative
- Generate hooks/scripts/landing copy
- Save generated outputs

### MCP Setup

- Show command to run MCP server
- Show client JSON config
- Show list of MCP tools

## Demo Dataset

Include a generated sample CSV:

- 2 platforms: Meta and Google
- 12 campaigns
- 40 adsets
- 120 ads/creatives
- 30 days of data
- Obvious patterns:
  - One clear winner
  - One wasted-spend campaign
  - One creative fatigue pattern
  - One high CTR / low CVR landing page mismatch
  - One low traffic / high ROAS scale opportunity

This makes the demo reliable even without real marketing data.

## Repository Structure

```text
AdOpsCopilot/
  README.md
  BUILD_PLAN.md
  pyproject.toml
  package.json
  apps/
    web/
      src/
      index.html
      vite.config.ts
  adops_copilot/
    api/
      main.py
      routes/
    core/
      metrics.py
      recommendations.py
      ai.py
      schemas.py
    storage/
      db.py
      models.py
    sample_data/
      demo_campaigns.csv
  adops_copilot_mcp/
    server.py
    tools.py
  tests/
  docs/
```

## Build Phases

### Phase 1: Foundation

- Scaffold repo.
- Create Python package.
- Create React app.
- Create SQLite models.
- Add sample CSV.
- Add upload/import endpoint.
- Add metric calculation module.

Exit criteria:

- User can import CSV and see computed totals.

### Phase 2: Dashboard

- Build layout.
- Add dataset selector.
- Add overview metric cards.
- Add trend chart.
- Add campaign table.
- Add platform/campaign filters.

Exit criteria:

- User can inspect campaign performance in a useful dashboard.

### Phase 3: Recommendations

- Implement deterministic recommendation rules.
- Generate action cards.
- Add action queue UI.
- Add Markdown export.

Exit criteria:

- Tool produces a concrete daily media buying action plan.

### Phase 4: AI Layer

- Add OpenAI provider.
- Add structured recommendation explanations.
- Add hooks/scripts/landing page generation.
- Save generated assets.

Exit criteria:

- Tool turns performance insights into new creative tests.

### Phase 5: MCP Server

- Add MCP stdio server.
- Expose analysis and generation tools.
- Share core modules with backend.
- Add MCP config snippet.

Exit criteria:

- AI client can ask the MCP server for performance analysis and action plans.

### Phase 6: Polish and Submission

- Add README.
- Add website or demo page if time allows.
- Record demo video.
- Add screenshots.
- Add one-click run instructions.
- Prepare contest submission text.

Exit criteria:

- Project is easy to understand in under 60 seconds.
- Demo proves business value.

## Suggested Timeline

### June 25

- Finalize plan.
- Scaffold project.
- Create sample data.
- Implement import and metrics.

### June 26

- Build dashboard shell.
- Build overview cards and charts.
- Build campaign table.

### June 27

- Implement recommendation engine.
- Build action queue.
- Add Markdown export.

### June 28

- Add AI generation for hooks, scripts, and landing page variants.
- Save generated assets.

### June 29

- Build MCP server and tools.
- Add MCP config examples.

### June 30

- Polish frontend.
- Add empty states, loading states, and sample dataset button.

### July 1

- Add tests for metrics and recommendation rules.
- Add README and screenshots.

### July 2

- Deploy or prepare reliable local demo.
- Record first demo video.

### July 3

- Refine based on demo gaps.
- Prepare contest submission.

### July 4

- Final test.
- Submit before 11:59 PM ET.

## What Not To Build First

Avoid these until the core demo works:

- Live Meta Ads API integration.
- Live Google Ads API integration.
- User accounts and billing.
- Multi-tenant SaaS architecture.
- Complex attribution modeling.
- Full drag-and-drop landing page builder.
- Automated ad uploading.

Those are good future features, but they can easily consume the whole contest window.

## Future Extensions

- Meta Ads API connector.
- Google Ads API connector.
- TikTok Ads API connector.
- Taboola API connector.
- Landing page screenshot and AI critique.
- Creative asset library.
- Slack daily action digest.
- Budget pacing alerts.
- Anomaly detection.
- Profit forecasting.
- Automated experiment planner.

## Winning Angle

The submission should emphasize:

> AdOps Copilot shortens the media buyer feedback loop. It turns raw performance exports into decisions, action cards, and new creative tests in minutes.

The strongest demo is not "look, it has AI." The strongest demo is:

> Here is a messy ad account export. In 30 seconds, the tool found wasted spend, identified what to scale, detected creative fatigue, and generated the next creative tests.

That is the story to build around.
