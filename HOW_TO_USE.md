# How To Use AdOps Copilot

AdOps Copilot is a performance marketing command center. It helps a media buyer import ad data, understand what is working, find waste, detect creative and landing-page issues, and turn the analysis into an action plan.

The easiest way to understand it is:

1. Load demo data or import a CSV.
2. Read the Overview to understand the account.
3. Use Campaigns, Creatives, and Segments to find the cause.
4. Use Actions, Landing, and Anomalies to decide what to do.
5. Use AI Lab and Report to create deliverables.

## First Run

Start the API:

```powershell
python -m adops_copilot.api.main
```

Start the web app:

```powershell
cd apps\web
npm run dev
```

Open:

```text
http://127.0.0.1:5173/
```

Click **Load demo** if you do not have a CSV yet.

## Importing Data

Use **Upload CSV** to import ad performance data.

The app previews the file before importing it. You can map each platform column to the internal AdOps Copilot fields.

Required fields:

- `date`
- `campaign`
- `spend`

Useful optional fields:

- `platform`
- `adset`
- `ad`
- `creative`
- `angle`
- `impressions`
- `clicks`
- `conversions`
- `revenue`
- `landing_page`
- `country`
- `device`

CSV templates are available while the API is running:

- `http://127.0.0.1:8787/templates/csv/generic`
- `http://127.0.0.1:8787/templates/csv/meta`
- `http://127.0.0.1:8787/templates/csv/google`
- `http://127.0.0.1:8787/templates/csv/tiktok`
- `http://127.0.0.1:8787/templates/csv/taboola`

## Why Some Links Show Plain Text Or JSON

Some URLs are API endpoints, not styled app pages.

For example:

- `/api/templates/csv/tiktok` returns raw CSV template text.
- `/api/mcp/tools` returns JSON describing the MCP tools.
- `/api/datasets/{id}/export/action-plan.md` returns a Markdown export.

This is expected. These endpoints are meant for the React app, downloads, scripts, MCP clients, or exported files. If you open them directly in the browser, the browser displays the raw response.

## Navigation

### Overview

Use this page first.

It shows the whole account state:

- total spend
- revenue
- profit
- ROAS
- CPA
- CTR
- trend over time
- platform mix
- strongest and weakest account signals

Use **Generate action plan** from here when you want the app to create a prioritized media buying queue.

### Campaigns

Use this page to inspect performance by campaign.

This answers questions like:

- Which campaigns spend the most?
- Which campaigns are profitable?
- Which campaigns have weak ROAS?
- Which campaigns have high CPA?

Campaigns with strong ROAS and enough conversions are scale candidates. Campaigns with high spend and weak ROAS are cut or hold candidates.

### Creatives

Use this page to inspect creative performance and fatigue.

This answers questions like:

- Which creatives are still working?
- Which creatives have declining CTR?
- Which creatives have rising CPA?
- Which assets need refreshes?

The fatigue score is a warning signal. Higher fatigue means the creative is more likely to need a new hook, angle, or visual pattern.

### Segments

Use this page to understand why performance differs across slices of the account.

It groups performance by:

- angle
- landing page
- country
- device

This is where you look for patterns. For example, one angle may work well on mobile but not desktop, or one landing page may convert much worse than another.

### Actions

Use this page as the daily media buyer work queue.

Each action card includes:

- priority
- severity
- confidence
- estimated dollar impact
- effort
- risk
- reason
- next step

This page is the answer to: "What should I do today?"

Use **Export Markdown** to generate a shareable action plan.

### Landing

Use this page to diagnose landing-page mismatch.

It looks for cases where ads get clicks but the landing page does not convert well.

This usually means one of these problems:

- the ad promise does not match the page headline
- the proof is weak or too low on the page
- the form or checkout has too much friction
- the page is not aligned with the audience intent

If a page has high CTR and low CVR, the creative may be doing its job while the landing page is losing the traffic.

### Anomalies

Use this page to catch recent performance changes.

It compares the most recent 7 days against the previous 7 days and flags:

- spend spikes
- ROAS drops
- CPA increases
- CTR drops

It also shows a budget plan:

- **Scale**: campaigns that can receive more budget
- **Cut**: campaigns where budget can be reduced
- **Protect**: campaigns that are not clear scale or cut candidates

This page is useful for same-day checks before increasing or reducing spend.

### Report

Use this page when you want a polished output.

It summarizes:

- open actions
- estimated impact
- budget reallocation opportunity
- top recommended moves

Use **Executive report** to export a Markdown report for a founder, client, manager, or team update.

Use **Action plan** to export the tactical media buying queue.

### AI Lab

Use this page to generate new marketing assets from the performance context.

It can generate:

- ad hooks
- video scripts
- creative briefs
- landing page variants

Use it after finding a winner, a fatigue issue, or a landing-page mismatch. The best workflow is not random generation. The best workflow is:

1. Find the performance signal.
2. Understand the angle or issue.
3. Generate the next test from that signal.

### MCP

Use this page if you want an AI client to operate AdOps Copilot through MCP.

It shows:

- the MCP command
- a sample client configuration
- the available MCP tools

This is useful when you want to ask an AI assistant questions like:

- "What should I cut today?"
- "Generate a daily action plan."
- "Which creatives are fatigued?"
- "Create a creative brief from the winning angle."

## Recommended Workflow

For a demo:

1. Click **Load demo**.
2. Open **Overview** and explain the account snapshot.
3. Click **Generate action plan**.
4. Open **Actions** and show the prioritized decisions.
5. Open **Landing** and show the mismatch diagnosis.
6. Open **Anomalies** and show pacing/budget issues.
7. Open **AI Lab** and generate a creative brief.
8. Open **Report** and export the executive report.

For real campaign work:

1. Upload a CSV export.
2. Confirm the column mapping.
3. Review Overview.
4. Check Campaigns and Creatives.
5. Check Segments for hidden patterns.
6. Generate Actions.
7. Use Landing and Anomalies for deeper diagnosis.
8. Export a report or generate new creative tests.

## How To Read The Metrics

- **Spend**: money spent on ads.
- **Revenue**: tracked revenue from conversions.
- **Profit**: revenue minus spend.
- **ROAS**: revenue divided by spend. Higher is better.
- **CPA**: spend divided by conversions. Lower is better.
- **CTR**: clicks divided by impressions. Shows ad appeal.
- **CVR**: conversions divided by clicks. Shows landing-page and offer strength.
- **CPC**: spend divided by clicks.
- **CPM**: spend per 1,000 impressions.
- **AOV**: revenue divided by conversions.

## Mental Model

AdOps Copilot is not just a dashboard.

The dashboard tells you what happened.
The action queue tells you what to do.
The AI Lab helps you create the next tests.
The report turns the work into something you can share.
