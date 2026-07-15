# AdOps Copilot Roadmap

This is the path from upgraded MVP to a publishable open-source product or SaaS.

## Built Now

- React command center with overview, campaigns, creatives, segments, actions, landing pages, anomalies, report mode, AI Lab, and MCP setup.
- FastAPI backend with SQLite persistence.
- Automatically seeded fake ad-performance database.
- CSV import with preview and column mapping.
- CSV templates for generic, Meta, Google, TikTok, and Taboola-style exports.
- KPI engine for spend, revenue, profit, CTR, CPC, CPM, CVR, CPA, ROAS, and AOV.
- Campaign, creative, angle, landing page, country, and device aggregation.
- Recommendation engine for wasted spend, scale opportunities, creative refreshes, landing-page mismatch, pacing anomalies, and budget reallocation.
- Action cards with priority, estimated dollar impact, effort, risk, and next step.
- Markdown action-plan and executive-report exports.
- AI-generation fallback for hooks, video scripts, creative briefs, and landing-page variants.
- MCP stdio server with expanded marketing operations tools.

## Most Important Next Fixes

1. **Make real imports excellent**
   - Add saved import presets per platform.
   - Add validation warnings for missing revenue, suspicious dates, and duplicated rows.
   - Add larger-file import progress and background processing.

2. **Add workflow ownership**
   - Assign actions to users.
   - Add action comments and status history.
   - Add due dates for "check before end of day" decisions.

3. **Add SaaS foundations**
   - Add authentication.
   - Add team/workspace separation.
   - Add billing-ready plan limits.
   - Add hosted database migrations.

4. **Add live integrations**
   - Meta Ads API.
   - Google Ads API.
   - TikTok Ads API.
   - Taboola API.
   - Optional webhook and scheduled imports.

5. **Add richer AI workflows**
   - Generate creative briefs directly from winning angles.
   - Generate landing-page rewrites for mismatch pages.
   - Generate a Slack-ready daily digest.
   - Add human approval before publishing generated assets.

## Later Product Polish

- Screenshots and GIFs in the README.
- Hosted demo site.
- Docker Compose for API, web, and database.
- Example CSV fixtures for every supported platform.
- Public API reference.
- SaaS landing page and pricing experiment.

## Winning Demo Story

The strongest contest demo should show:

1. A messy account with multiple platforms and hidden problems.
2. AdOps Copilot already has realistic data in SQLite.
3. The dashboard reveals the account state.
4. Segment intelligence shows angle, landing page, device, and country differences.
5. The action queue says exactly what to pause, scale, refresh, and rewrite.
6. AI Lab turns the winning/losing signals into new creative tests.
7. MCP tools expose the same intelligence to an AI client.

The point is not "AI wrote some ad copy." The point is:

> AdOps Copilot turns performance data into media-buyer decisions.
