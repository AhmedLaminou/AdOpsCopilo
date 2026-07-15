import React from "react";
import ReactDOM from "react-dom/client";
import {
  Activity,
  BarChart3,
  BrainCircuit,
  ClipboardList,
  Database,
  FileUp,
  Gauge,
  Layers3,
  LineChart as LineChartIcon,
  LayoutDashboard,
  Play,
  Sparkles,
  TerminalSquare,
  Wand2
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import "./styles.css";

const API_BASE = "/api";

type Dataset = {
  id: number;
  name: string;
  source_filename?: string | null;
  created_at: string;
  row_count: number;
  notes?: string | null;
};

type Summary = {
  spend: number;
  revenue: number;
  profit: number;
  impressions: number;
  clicks: number;
  conversions: number;
  ctr: number;
  cpc: number;
  cpm: number;
  cvr: number;
  cpa: number;
  roas: number;
  aov: number;
};

type Metric = Summary & {
  key: string;
  platform?: string | null;
  campaign?: string | null;
  creative?: string | null;
  angle?: string | null;
  date?: string | null;
  fatigue_score?: number | null;
  status?: string | null;
};

type ActionCard = {
  id: number;
  dataset_id: number;
  action_type: string;
  title: string;
  target_type: string;
  target_name: string;
  platform?: string | null;
  severity: "low" | "medium" | "high";
  confidence: number;
  reason: string;
  suggested_next_step: string;
  expected_impact?: string | null;
  estimated_impact?: number | null;
  priority: number;
  risk?: string | null;
  effort: "low" | "medium" | "high";
  status: string;
};

type Overview = {
  summary: Summary;
  trend: Metric[];
  platforms: Metric[];
  top_campaigns: Metric[];
  waste_campaigns: Metric[];
  fatigued_creatives: Metric[];
};

type Profile = {
  row_count: number;
  first_date: string;
  last_date: string;
  platforms: number;
  campaigns: number;
  adsets: number;
  ads: number;
  creatives: number;
  angles: number;
  landing_pages: number;
  countries: number;
  devices: number;
};

type SegmentResponse = {
  angles: Metric[];
  adsets: Metric[];
  landing_pages: Metric[];
  countries: Metric[];
  devices: Metric[];
};

type Insights = {
  profile: Profile;
  best_campaign: Metric | null;
  largest_waste: Metric | null;
  highest_spend: Metric | null;
  most_fatigued: Metric | null;
  urgent_actions: ActionCard[];
};

type McpTool = {
  name: string;
  category: string;
  description: string;
  example: string;
};

type CsvPreview = {
  columns: string[];
  mapping: Record<string, string>;
  rows: Record<string, string>[];
};

type Mismatch = {
  landing_page: string;
  platform?: string | null;
  campaign?: string | null;
  severity: "medium" | "high";
  diagnosis: string;
  next_step: string;
  estimated_revenue_lift: number;
  metrics: Metric;
};

type Anomaly = {
  kind: string;
  title: string;
  campaign: string;
  platform?: string | null;
  severity: "medium" | "high";
  change: number;
  recommendation: string;
  recent: Summary;
  previous: Summary;
};

type BudgetPlan = {
  cut_budget: number;
  scale_budget: number;
  reallocated_budget: number;
  scale: Metric[];
  cut: Metric[];
  protect: Metric[];
};

type TabId =
  | "overview"
  | "campaigns"
  | "creatives"
  | "segments"
  | "actions"
  | "landing"
  | "anomalies"
  | "report"
  | "ai"
  | "mcp";

const emptySummary: Summary = {
  spend: 0,
  revenue: 0,
  profit: 0,
  impressions: 0,
  clicks: 0,
  conversions: 0,
  ctr: 0,
  cpc: 0,
  cpm: 0,
  cvr: 0,
  cpa: 0,
  roas: 0,
  aov: 0
};

function App() {
  const [tab, setTab] = React.useState<TabId>("overview");
  const [datasets, setDatasets] = React.useState<Dataset[]>([]);
  const [datasetId, setDatasetId] = React.useState<number | null>(null);
  const [overview, setOverview] = React.useState<Overview | null>(null);
  const [campaigns, setCampaigns] = React.useState<Metric[]>([]);
  const [creatives, setCreatives] = React.useState<Metric[]>([]);
  const [segments, setSegments] = React.useState<SegmentResponse | null>(null);
  const [profile, setProfile] = React.useState<Profile | null>(null);
  const [insights, setInsights] = React.useState<Insights | null>(null);
  const [actions, setActions] = React.useState<ActionCard[]>([]);
  const [mismatches, setMismatches] = React.useState<Mismatch[]>([]);
  const [anomalies, setAnomalies] = React.useState<Anomaly[]>([]);
  const [budgetPlan, setBudgetPlan] = React.useState<BudgetPlan | null>(null);
  const [tools, setTools] = React.useState<McpTool[]>([]);
  const [pendingFile, setPendingFile] = React.useState<File | null>(null);
  const [preview, setPreview] = React.useState<CsvPreview | null>(null);
  const [mapping, setMapping] = React.useState<Record<string, string>>({});
  const [isBusy, setIsBusy] = React.useState(false);
  const [notice, setNotice] = React.useState("Load a demo dataset or upload campaign CSV data.");
  const [generated, setGenerated] = React.useState("");
  const [assetType, setAssetType] = React.useState("hooks");
  const [product, setProduct] = React.useState("an AI-powered marketing optimization tool");
  const [audience, setAudience] = React.useState("media buyers and affiliate marketers");
  const [angle, setAngle] = React.useState("turning campaign data into daily decisions");

  React.useEffect(() => {
    refreshDatasets();
  }, []);

  React.useEffect(() => {
    if (datasetId) {
      refreshDataset(datasetId);
    }
  }, [datasetId]);

  async function api<T>(path: string, init?: RequestInit): Promise<T> {
    const response = await fetch(`${API_BASE}${path}`, init);
    if (!response.ok) {
      const body = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(body.detail || response.statusText);
    }
    return response.json() as Promise<T>;
  }

  async function refreshDatasets() {
    const [result, toolResult] = await Promise.all([
      api<{ datasets: Dataset[] }>("/datasets"),
      api<{ tools: McpTool[] }>("/mcp/tools")
    ]);
    setTools(toolResult.tools);
    if (!result.datasets.length) {
      const seeded = await api<{ dataset: Dataset }>("/sample/load", { method: "POST" });
      result.datasets = [seeded.dataset];
    }
    setDatasets(result.datasets);
    if (!datasetId && result.datasets.length) {
      setDatasetId(result.datasets[0].id);
    }
  }

  async function refreshDataset(id: number) {
    setIsBusy(true);
    try {
      const [
        overviewResult,
        campaignsResult,
        creativesResult,
        segmentsResult,
        profileResult,
        insightsResult,
        actionsResult,
        mismatchResult,
        anomalyResult,
        budgetResult
      ] = await Promise.all([
        api<Overview>(`/datasets/${id}/overview`),
        api<{ campaigns: Metric[] }>(`/datasets/${id}/campaigns`),
        api<{ creatives: Metric[] }>(`/datasets/${id}/creatives`),
        api<SegmentResponse>(`/datasets/${id}/segments`),
        api<{ profile: Profile }>(`/datasets/${id}/profile`),
        api<Insights>(`/datasets/${id}/insights`),
        api<{ actions: ActionCard[] }>(`/datasets/${id}/actions`),
        api<{ mismatches: Mismatch[] }>(`/datasets/${id}/landing-pages/mismatches`),
        api<{ anomalies: Anomaly[] }>(`/datasets/${id}/anomalies`),
        api<BudgetPlan>(`/datasets/${id}/budget-plan`)
      ]);
      setOverview(overviewResult);
      setCampaigns(campaignsResult.campaigns);
      setCreatives(creativesResult.creatives);
      setSegments(segmentsResult);
      setProfile(profileResult.profile);
      setInsights(insightsResult);
      setActions(actionsResult.actions);
      setMismatches(mismatchResult.mismatches);
      setAnomalies(anomalyResult.anomalies);
      setBudgetPlan(budgetResult);
      setNotice("Dataset ready.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Failed to load dataset.");
    } finally {
      setIsBusy(false);
    }
  }

  async function loadDemo() {
    setIsBusy(true);
    try {
      const result = await api<{ dataset: Dataset }>("/sample/reset", { method: "POST" });
      setNotice("Fresh rich demo dataset seeded into SQLite.");
      await refreshDatasets();
      setDatasetId(result.dataset.id);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Failed to load demo data.");
    } finally {
      setIsBusy(false);
    }
  }

  async function prepareCsv(file: File) {
    const form = new FormData();
    form.append("file", file);
    setIsBusy(true);
    try {
      const result = await api<CsvPreview>("/datasets/preview", {
        method: "POST",
        body: form
      });
      setPendingFile(file);
      setPreview(result);
      setMapping(result.mapping);
      setNotice(`Previewing ${file.name}. Confirm the column mapping to import.`);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "CSV preview failed.");
    } finally {
      setIsBusy(false);
    }
  }

  async function confirmCsvImport() {
    if (!pendingFile) return;
    const form = new FormData();
    form.append("file", pendingFile);
    form.append("mapping_json", JSON.stringify(mapping));
    setIsBusy(true);
    try {
      const result = await api<{ dataset: Dataset }>("/datasets/upload", {
        method: "POST",
        body: form
      });
      setNotice(`Imported ${pendingFile.name}.`);
      setPendingFile(null);
      setPreview(null);
      setMapping({});
      await refreshDatasets();
      setDatasetId(result.dataset.id);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "CSV import failed.");
    } finally {
      setIsBusy(false);
    }
  }

  function cancelCsvImport() {
    setPendingFile(null);
    setPreview(null);
    setMapping({});
    setNotice("CSV import canceled.");
  }

  async function analyze() {
    if (!datasetId) return;
    setIsBusy(true);
    try {
      const result = await api<{ actions: ActionCard[] }>(`/datasets/${datasetId}/analyze`, {
        method: "POST"
      });
      setActions(result.actions);
      setNotice("Action plan refreshed.");
      setTab("actions");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Analysis failed.");
    } finally {
      setIsBusy(false);
    }
  }

  async function generate() {
    if (!datasetId) return;
    setIsBusy(true);
    try {
      const result = await api<{ asset: { content: string } }>(`/datasets/${datasetId}/generate/${assetType}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product, audience, angle, tone: "direct response" })
      });
      setGenerated(result.asset.content);
      setNotice("Generated new creative output.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Generation failed.");
    } finally {
      setIsBusy(false);
    }
  }

  const selectedDataset = datasets.find((dataset) => dataset.id === datasetId);
  const summary = overview?.summary ?? emptySummary;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">AC</div>
          <div>
            <strong>AdOps Copilot</strong>
            <span>Media buying command center</span>
          </div>
        </div>
        <nav className="nav">
          <NavButton icon={<LayoutDashboard />} label="Overview" tab="overview" active={tab} onClick={setTab} />
          <NavButton icon={<BarChart3 />} label="Campaigns" tab="campaigns" active={tab} onClick={setTab} />
          <NavButton icon={<Activity />} label="Creatives" tab="creatives" active={tab} onClick={setTab} />
          <NavButton icon={<Layers3 />} label="Segments" tab="segments" active={tab} onClick={setTab} />
          <NavButton icon={<ClipboardList />} label="Actions" tab="actions" active={tab} onClick={setTab} />
          <NavButton icon={<LineChartIcon />} label="Landing" tab="landing" active={tab} onClick={setTab} />
          <NavButton icon={<Gauge />} label="Anomalies" tab="anomalies" active={tab} onClick={setTab} />
          <NavButton icon={<BrainCircuit />} label="Report" tab="report" active={tab} onClick={setTab} />
          <NavButton icon={<Wand2 />} label="AI Lab" tab="ai" active={tab} onClick={setTab} />
          <NavButton icon={<TerminalSquare />} label="MCP" tab="mcp" active={tab} onClick={setTab} />
        </nav>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Performance intelligence</p>
            <h1>{selectedDataset?.name ?? "No dataset loaded"}</h1>
          </div>
          <div className="controls">
            <select value={datasetId ?? ""} onChange={(event) => setDatasetId(Number(event.target.value))}>
              <option value="" disabled>
                Select dataset
              </option>
              {datasets.map((dataset) => (
                <option key={dataset.id} value={dataset.id}>
                  {dataset.name} ({dataset.row_count} rows)
                </option>
              ))}
            </select>
            <label className="icon-button">
              <FileUp size={18} />
              <span>Upload CSV</span>
              <input
                type="file"
                accept=".csv,text/csv"
                onChange={(event) => {
                  const file = event.target.files?.[0];
                  if (file) prepareCsv(file);
                  event.currentTarget.value = "";
                }}
              />
            </label>
            <button className="primary-button" onClick={loadDemo} disabled={isBusy}>
              <Play size={18} />
              Load demo
            </button>
          </div>
        </header>

        <div className="status-line">
          <span className={isBusy ? "pulse-dot active" : "pulse-dot"} />
          {notice}
        </div>

        <div className="template-links">
          <span>CSV templates</span>
          {["generic", "meta", "google", "tiktok", "taboola"].map((platform) => (
            <a key={platform} href={`${API_BASE}/templates/csv/${platform}`} download={`adops-${platform}-template.csv`}>
              {platform}
            </a>
          ))}
        </div>

        {preview && (
          <CsvMappingPanel
            preview={preview}
            mapping={mapping}
            setMapping={setMapping}
            onImport={confirmCsvImport}
            onCancel={cancelCsvImport}
            disabled={isBusy}
          />
        )}

        {tab === "overview" && (
          <OverviewView
            summary={summary}
            overview={overview}
            campaigns={campaigns}
            profile={profile}
            insights={insights}
            onAnalyze={analyze}
          />
        )}
        {tab === "campaigns" && <CampaignTable campaigns={campaigns} />}
        {tab === "creatives" && <CreativesView creatives={creatives} />}
        {tab === "segments" && <SegmentsView segments={segments} />}
        {tab === "actions" && <ActionsView actions={actions} datasetId={datasetId} onAnalyze={analyze} />}
        {tab === "landing" && <LandingView mismatches={mismatches} datasetId={datasetId} />}
        {tab === "anomalies" && <AnomalyView anomalies={anomalies} budgetPlan={budgetPlan} />}
        {tab === "report" && <ReportView datasetId={datasetId} actions={actions} budgetPlan={budgetPlan} />}
        {tab === "ai" && (
          <AiLab
            assetType={assetType}
            setAssetType={setAssetType}
            product={product}
            setProduct={setProduct}
            audience={audience}
            setAudience={setAudience}
            angle={angle}
            setAngle={setAngle}
            generated={generated}
            onGenerate={generate}
            disabled={!datasetId || isBusy}
          />
        )}
        {tab === "mcp" && <McpView tools={tools} />}
      </main>
    </div>
  );
}

function NavButton({
  icon,
  label,
  tab,
  active,
  onClick
}: {
  icon: React.ReactNode;
  label: string;
  tab: TabId;
  active: TabId;
  onClick: (tab: TabId) => void;
}) {
  return (
    <button className={active === tab ? "nav-button active" : "nav-button"} onClick={() => onClick(tab)}>
      {icon}
      <span>{label}</span>
    </button>
  );
}

function OverviewView({
  summary,
  overview,
  campaigns,
  profile,
  insights,
  onAnalyze
}: {
  summary: Summary;
  overview: Overview | null;
  campaigns: Metric[];
  profile: Profile | null;
  insights: Insights | null;
  onAnalyze: () => void;
}) {
  return (
    <section className="stack">
      <ProfileStrip profile={profile} />

      <div className="kpi-grid">
        <Kpi label="Spend" value={money(summary.spend)} />
        <Kpi label="Revenue" value={money(summary.revenue)} tone="green" />
        <Kpi label="Profit" value={money(summary.profit)} tone={summary.profit >= 0 ? "green" : "red"} />
        <Kpi label="ROAS" value={`${summary.roas.toFixed(2)}x`} tone={summary.roas >= 1.5 ? "green" : "amber"} />
        <Kpi label="CPA" value={money(summary.cpa)} />
        <Kpi label="CTR" value={`${summary.ctr.toFixed(2)}%`} />
      </div>

      <div className="panel-grid">
        <section className="panel wide">
          <div className="panel-header">
            <div>
              <p className="eyebrow">Trend</p>
              <h2>Spend, revenue, and ROAS</h2>
            </div>
            <button className="primary-button" onClick={onAnalyze}>
              <BrainCircuit size={18} />
              Generate action plan
            </button>
          </div>
          <ChartFrame>
            <LineChart data={overview?.trend ?? []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="key" minTickGap={24} />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip formatter={(value) => (typeof value === "number" ? value.toFixed(2) : String(value ?? ""))} />
              <Legend />
              <Line yAxisId="left" type="monotone" dataKey="spend" stroke="#2563eb" strokeWidth={2} dot={false} />
              <Line yAxisId="left" type="monotone" dataKey="revenue" stroke="#059669" strokeWidth={2} dot={false} />
              <Line yAxisId="right" type="monotone" dataKey="roas" stroke="#d97706" strokeWidth={2} dot={false} />
            </LineChart>
          </ChartFrame>
        </section>

        <section className="panel">
          <p className="eyebrow">Platform mix</p>
          <h2>Spend by channel</h2>
          <ChartFrame>
            <BarChart data={overview?.platforms ?? []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="key" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="spend" fill="#2563eb" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ChartFrame>
        </section>
      </div>

      <InsightBoard insights={insights} />

      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Campaign scan</p>
            <h2>Top performance signals</h2>
          </div>
        </div>
        <div className="signal-grid">
          {campaigns.slice(0, 6).map((campaign) => (
            <Signal key={campaign.key} metric={campaign} />
          ))}
        </div>
      </section>
    </section>
  );
}

function ProfileStrip({ profile }: { profile: Profile | null }) {
  if (!profile) {
    return null;
  }
  const items = [
    ["Rows", profile.row_count.toLocaleString()],
    ["Dates", `${profile.first_date} to ${profile.last_date}`],
    ["Platforms", profile.platforms],
    ["Campaigns", profile.campaigns],
    ["Adsets", profile.adsets],
    ["Ads", profile.ads],
    ["Creatives", profile.creatives],
    ["Angles", profile.angles]
  ];
  return (
    <section className="profile-strip">
      <div className="profile-title">
        <Database size={18} />
        <span>SQLite data profile</span>
      </div>
      {items.map(([label, value]) => (
        <div className="profile-item" key={label}>
          <span>{label}</span>
          <strong>{value}</strong>
        </div>
      ))}
    </section>
  );
}

function InsightBoard({ insights }: { insights: Insights | null }) {
  if (!insights) {
    return null;
  }
  const cards = [
    {
      label: "Best campaign",
      title: insights.best_campaign?.key ?? "No signal yet",
      value: insights.best_campaign ? `${insights.best_campaign.roas.toFixed(2)}x ROAS` : "-"
    },
    {
      label: "Largest waste",
      title: insights.largest_waste?.key ?? "No signal yet",
      value: insights.largest_waste ? `${insights.largest_waste.roas.toFixed(2)}x ROAS` : "-"
    },
    {
      label: "Highest spend",
      title: insights.highest_spend?.key ?? "No signal yet",
      value: insights.highest_spend ? money(insights.highest_spend.spend) : "-"
    },
    {
      label: "Most fatigued",
      title: insights.most_fatigued?.key ?? "No signal yet",
      value: insights.most_fatigued ? `${(insights.most_fatigued.fatigue_score ?? 0).toFixed(1)} fatigue` : "-"
    }
  ];
  return (
    <section className="insight-grid">
      {cards.map((card) => (
        <article className="insight-card" key={card.label}>
          <span>{card.label}</span>
          <h3>{card.title}</h3>
          <strong>{card.value}</strong>
        </article>
      ))}
    </section>
  );
}

function CampaignTable({ campaigns }: { campaigns: Metric[] }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Campaigns</p>
          <h2>Sortable performance view</h2>
        </div>
      </div>
      <MetricTable metrics={campaigns} primaryLabel="Campaign" />
    </section>
  );
}

function CreativesView({ creatives }: { creatives: Metric[] }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Creative intelligence</p>
          <h2>Fatigue and angle performance</h2>
        </div>
      </div>
      <MetricTable metrics={creatives} primaryLabel="Creative" showFatigue />
    </section>
  );
}

function SegmentsView({ segments }: { segments: SegmentResponse | null }) {
  if (!segments) {
    return <div className="empty">No segment data loaded yet.</div>;
  }
  return (
    <section className="stack">
      <SegmentPanel title="Angles" metrics={segments.angles} />
      <SegmentPanel title="Landing pages" metrics={segments.landing_pages} />
      <div className="panel-grid">
        <SegmentPanel title="Countries" metrics={segments.countries} compact />
        <SegmentPanel title="Devices" metrics={segments.devices} compact />
      </div>
    </section>
  );
}

function SegmentPanel({ title, metrics, compact }: { title: string; metrics: Metric[]; compact?: boolean }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Segment intelligence</p>
          <h2>{title}</h2>
        </div>
      </div>
      <MetricTable metrics={metrics.slice(0, compact ? 8 : 14)} primaryLabel={title.slice(0, -1) || title} />
    </section>
  );
}

function ActionsView({
  actions,
  datasetId,
  onAnalyze
}: {
  actions: ActionCard[];
  datasetId: number | null;
  onAnalyze: () => void;
}) {
  return (
    <section className="stack">
      <div className="panel-header floating">
        <div>
          <p className="eyebrow">Action queue</p>
          <h2>Daily media buying plan</h2>
        </div>
        <div className="actions-row">
          <button className="secondary-button" onClick={onAnalyze}>
            <Gauge size={18} />
            Re-analyze
          </button>
          <button
            className="primary-button"
            onClick={() => datasetId && window.open(`${API_BASE}/datasets/${datasetId}/export/action-plan.md`, "_blank")}
            disabled={!datasetId}
          >
            <ClipboardList size={18} />
            Export Markdown
          </button>
        </div>
      </div>
      <div className="action-grid">
        {actions.map((action) => (
          <article className={`action-card ${action.severity}`} key={action.id}>
            <div className="action-meta">
              <span>P{action.priority} · {action.severity}</span>
              <span>{Math.round(action.confidence * 100)}% confidence</span>
            </div>
            <h3>{action.title}</h3>
            <p>{action.reason}</p>
            <div className="action-metrics">
              <span>{money(action.estimated_impact ?? 0)} est. impact</span>
              <span>{action.effort} effort</span>
              <span>{action.risk ?? "controlled risk"}</span>
            </div>
            {action.expected_impact && <p className="impact-note">{action.expected_impact}</p>}
            <strong>{action.suggested_next_step}</strong>
          </article>
        ))}
        {!actions.length && <div className="empty">No actions yet. Generate an action plan from the overview.</div>}
      </div>
    </section>
  );
}

function AiLab({
  assetType,
  setAssetType,
  product,
  setProduct,
  audience,
  setAudience,
  angle,
  setAngle,
  generated,
  onGenerate,
  disabled
}: {
  assetType: string;
  setAssetType: (value: string) => void;
  product: string;
  setProduct: (value: string) => void;
  audience: string;
  setAudience: (value: string) => void;
  angle: string;
  setAngle: (value: string) => void;
  generated: string;
  onGenerate: () => void;
  disabled: boolean;
}) {
  return (
    <section className="ai-layout">
      <div className="panel">
        <p className="eyebrow">AI Lab</p>
        <h2>Generate next tests</h2>
        <div className="form-grid">
          <label>
            Asset
            <select value={assetType} onChange={(event) => setAssetType(event.target.value)}>
              <option value="hooks">Ad hooks</option>
              <option value="video_scripts">Video scripts</option>
              <option value="creative_brief">Creative brief</option>
              <option value="landing_page">Landing page</option>
            </select>
          </label>
          <label>
            Product
            <input value={product} onChange={(event) => setProduct(event.target.value)} />
          </label>
          <label>
            Audience
            <input value={audience} onChange={(event) => setAudience(event.target.value)} />
          </label>
          <label>
            Angle
            <input value={angle} onChange={(event) => setAngle(event.target.value)} />
          </label>
        </div>
        <button className="primary-button full" onClick={onGenerate} disabled={disabled}>
          <Sparkles size={18} />
          Generate
        </button>
      </div>
      <div className="panel output-panel">
        <p className="eyebrow">Output</p>
        <pre>{generated || "Generated copy will appear here."}</pre>
      </div>
    </section>
  );
}

function McpView({ tools }: { tools: McpTool[] }) {
  return (
    <section className="stack">
      <section className="panel">
        <p className="eyebrow">MCP server</p>
        <h2>Use AdOps Copilot from an AI client</h2>
        <div className="code-grid">
          <pre>{`adops-copilot-mcp`}</pre>
          <pre>{`{
  "mcpServers": {
    "adops-copilot": {
      "command": "adops-copilot-mcp",
      "args": []
    }
  }
}`}</pre>
        </div>
      </section>
      <section className="tool-catalog">
        {tools.map((tool) => (
          <article className="tool-card" key={tool.name}>
            <span>{tool.category}</span>
            <h3>{tool.name}</h3>
            <p>{tool.description}</p>
            <code>{tool.example}</code>
          </article>
        ))}
      </section>
    </section>
  );
}

const CSV_FIELDS = [
  "date",
  "platform",
  "account",
  "campaign",
  "adset",
  "ad",
  "creative",
  "angle",
  "spend",
  "impressions",
  "clicks",
  "conversions",
  "revenue",
  "landing_page",
  "country",
  "device"
];

const REQUIRED_CSV_FIELDS = ["date", "campaign", "spend"];

function CsvMappingPanel({
  preview,
  mapping,
  setMapping,
  onImport,
  onCancel,
  disabled
}: {
  preview: CsvPreview;
  mapping: Record<string, string>;
  setMapping: (mapping: Record<string, string>) => void;
  onImport: () => void;
  onCancel: () => void;
  disabled: boolean;
}) {
  const missing = REQUIRED_CSV_FIELDS.filter((field) => !mapping[field]);
  const previewColumns = preview.columns.slice(0, 8);

  return (
    <section className="panel mapper-panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">CSV import</p>
          <h2>Map platform columns</h2>
        </div>
        <div className="actions-row">
          <button className="secondary-button" onClick={onCancel} disabled={disabled}>
            Cancel
          </button>
          <button className="primary-button" onClick={onImport} disabled={disabled || missing.length > 0}>
            Import dataset
          </button>
        </div>
      </div>
      {missing.length > 0 && (
        <div className="warning-strip">Required mapping missing: {missing.join(", ")}</div>
      )}
      <div className="mapper-grid">
        {CSV_FIELDS.map((field) => (
          <label key={field}>
            {field.replace("_", " ")}
            <select
              value={mapping[field] ?? ""}
              onChange={(event) => setMapping({ ...mapping, [field]: event.target.value })}
            >
              <option value="">Not mapped</option>
              {preview.columns.map((column) => (
                <option key={column} value={column}>
                  {column}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      <div className="table-wrap preview-table">
        <table>
          <thead>
            <tr>
              {previewColumns.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {preview.rows.map((row, index) => (
              <tr key={index}>
                {previewColumns.map((column) => (
                  <td key={column}>{row[column]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function LandingView({ mismatches, datasetId }: { mismatches: Mismatch[]; datasetId: number | null }) {
  return (
    <section className="stack">
      <div className="panel-header floating">
        <div>
          <p className="eyebrow">Landing page intelligence</p>
          <h2>Click intent versus conversion reality</h2>
        </div>
        <button
          className="primary-button"
          onClick={() => datasetId && window.open(`${API_BASE}/datasets/${datasetId}/export/executive-report.md`, "_blank")}
          disabled={!datasetId}
        >
          <ClipboardList size={18} />
          Export report
        </button>
      </div>
      <div className="landing-grid">
        {mismatches.map((item) => (
          <article className={`landing-card ${item.severity}`} key={item.landing_page}>
            <div className="action-meta">
              <span>{item.severity} mismatch</span>
              <span>{money(item.estimated_revenue_lift)} lift</span>
            </div>
            <h3>{item.landing_page}</h3>
            <p className="context-line">{[item.platform, item.campaign].filter(Boolean).join(" · ")}</p>
            <p>{item.diagnosis}</p>
            <div className="mini-metrics">
              <span>{item.metrics.ctr.toFixed(2)}% CTR</span>
              <span>{item.metrics.cvr.toFixed(2)}% CVR</span>
              <span>{item.metrics.roas.toFixed(2)}x ROAS</span>
            </div>
            <strong>{item.next_step}</strong>
          </article>
        ))}
        {!mismatches.length && <div className="empty">No landing-page mismatch detected in this dataset.</div>}
      </div>
    </section>
  );
}

function AnomalyView({ anomalies, budgetPlan }: { anomalies: Anomaly[]; budgetPlan: BudgetPlan | null }) {
  return (
    <section className="stack">
      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Budget plan</p>
            <h2>Cut, scale, protect</h2>
          </div>
        </div>
        <div className="budget-grid">
          <BudgetStat label="Cut budget" value={money(budgetPlan?.cut_budget ?? 0)} tone="red" />
          <BudgetStat label="Scale budget" value={money(budgetPlan?.scale_budget ?? 0)} tone="green" />
          <BudgetStat label="Reallocated" value={money(budgetPlan?.reallocated_budget ?? 0)} tone="amber" />
        </div>
        <div className="budget-columns">
          <BudgetColumn title="Scale" metrics={budgetPlan?.scale ?? []} />
          <BudgetColumn title="Cut" metrics={budgetPlan?.cut ?? []} />
          <BudgetColumn title="Protect" metrics={budgetPlan?.protect ?? []} />
        </div>
      </section>

      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Pacing and anomalies</p>
            <h2>Last 7 days versus prior 7 days</h2>
          </div>
        </div>
        <div className="anomaly-list">
          {anomalies.map((item) => (
            <article className={`anomaly-card ${item.severity}`} key={`${item.kind}-${item.campaign}`}>
              <div>
                <span className={`badge ${item.severity}`}>{item.kind.replace("_", " ")}</span>
                <h3>{item.title}</h3>
                <p>{item.campaign}</p>
              </div>
              <div className="anomaly-change">{formatChange(item.change)}</div>
              <strong>{item.recommendation}</strong>
            </article>
          ))}
          {!anomalies.length && <div className="empty">No pacing anomaly detected over the recent comparison window.</div>}
        </div>
      </section>
    </section>
  );
}

function BudgetColumn({ title, metrics }: { title: string; metrics: Metric[] }) {
  return (
    <div className="budget-column">
      <h3>{title}</h3>
      {metrics.slice(0, 4).map((metric) => (
        <div className="budget-row" key={metric.key}>
          <span>{metric.key}</span>
          <strong>{metric.roas.toFixed(2)}x</strong>
        </div>
      ))}
      {!metrics.length && <p>No candidates.</p>}
    </div>
  );
}

function BudgetStat({ label, value, tone }: { label: string; value: string; tone?: string }) {
  return (
    <div className={`budget-stat ${tone ?? ""}`}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ReportView({
  datasetId,
  actions,
  budgetPlan
}: {
  datasetId: number | null;
  actions: ActionCard[];
  budgetPlan: BudgetPlan | null;
}) {
  const totalImpact = actions.reduce((sum, action) => sum + (action.estimated_impact ?? 0), 0);
  return (
    <section className="stack">
      <section className="panel report-panel">
        <p className="eyebrow">Demo and board-ready mode</p>
        <h2>Executive action package</h2>
        <div className="report-actions">
          <button
            className="primary-button"
            onClick={() => datasetId && window.open(`${API_BASE}/datasets/${datasetId}/export/executive-report.md`, "_blank")}
            disabled={!datasetId}
          >
            <ClipboardList size={18} />
            Executive report
          </button>
          <button
            className="secondary-button"
            onClick={() => datasetId && window.open(`${API_BASE}/datasets/${datasetId}/export/action-plan.md`, "_blank")}
            disabled={!datasetId}
          >
            Action plan
          </button>
        </div>
      </section>

      <div className="kpi-grid compact">
        <Kpi label="Open actions" value={String(actions.length)} />
        <Kpi label="Estimated impact" value={money(totalImpact)} tone="green" />
        <Kpi label="Reallocation" value={money(budgetPlan?.reallocated_budget ?? 0)} tone="amber" />
        <Kpi label="Scale candidates" value={String(budgetPlan?.scale.length ?? 0)} />
      </div>

      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Highest priority</p>
            <h2>Top recommended moves</h2>
          </div>
        </div>
        <div className="report-list">
          {actions.slice(0, 8).map((action) => (
            <div className="report-row" key={action.id}>
              <span>P{action.priority}</span>
              <strong>{action.title}</strong>
              <em>{money(action.estimated_impact ?? 0)}</em>
            </div>
          ))}
          {!actions.length && <div className="empty">Generate an action plan to populate the report.</div>}
        </div>
      </section>
    </section>
  );
}

function Kpi({ label, value, tone }: { label: string; value: string; tone?: string }) {
  return (
    <div className={`kpi ${tone ?? ""}`}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ChartFrame({ children }: { children: React.ReactElement }) {
  return (
    <div className="chart-frame">
      <ResponsiveContainer width="100%" height="100%">
        {children}
      </ResponsiveContainer>
    </div>
  );
}

function Signal({ metric }: { metric: Metric }) {
  return (
    <article className="signal">
      <div>
        <span className={`badge ${metric.status ?? "monitor"}`}>{metric.status ?? "monitor"}</span>
        <h3>{metric.key}</h3>
      </div>
      <dl>
        <div>
          <dt>ROAS</dt>
          <dd>{metric.roas.toFixed(2)}x</dd>
        </div>
        <div>
          <dt>CPA</dt>
          <dd>{money(metric.cpa)}</dd>
        </div>
        <div>
          <dt>Spend</dt>
          <dd>{money(metric.spend)}</dd>
        </div>
      </dl>
    </article>
  );
}

function MetricTable({ metrics, primaryLabel, showFatigue }: { metrics: Metric[]; primaryLabel: string; showFatigue?: boolean }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>{primaryLabel}</th>
            <th>Platform</th>
            <th>Spend</th>
            <th>Revenue</th>
            <th>Profit</th>
            <th>ROAS</th>
            <th>CPA</th>
            <th>CTR</th>
            <th>CVR</th>
            {showFatigue && <th>Fatigue</th>}
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric) => (
            <tr key={metric.key}>
              <td className="strong-cell">{metric.key}</td>
              <td>{metric.platform ?? "Mixed"}</td>
              <td>{money(metric.spend)}</td>
              <td>{money(metric.revenue)}</td>
              <td>{money(metric.profit)}</td>
              <td>{metric.roas.toFixed(2)}x</td>
              <td>{money(metric.cpa)}</td>
              <td>{metric.ctr.toFixed(2)}%</td>
              <td>{metric.cvr.toFixed(2)}%</td>
              {showFatigue && <td>{(metric.fatigue_score ?? 0).toFixed(1)}</td>}
              <td>
                <span className={`badge ${metric.status ?? "monitor"}`}>{metric.status ?? "monitor"}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!metrics.length && <div className="empty">No metrics yet.</div>}
    </div>
  );
}

function money(value: number) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0
  }).format(value || 0);
}

function formatChange(value: number) {
  const sign = value > 0 ? "+" : "";
  return `${sign}${Math.round(value)}%`;
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
