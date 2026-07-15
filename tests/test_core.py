from __future__ import annotations

import unittest

from adops_copilot.core.metrics import aggregate, creative_fatigue, parse_csv, summarize_rows
from adops_copilot.core.recommendations import action_plan_markdown, generate_actions
from adops_copilot.core.sample_data import generate_demo_rows


class CoreMetricsTests(unittest.TestCase):
    def test_sample_data_produces_marketing_metrics(self) -> None:
        rows = [row.model_dump(mode="json") for row in generate_demo_rows(days=10)]
        summary = summarize_rows(rows)

        self.assertGreater(summary.spend, 0)
        self.assertGreater(summary.revenue, 0)
        self.assertGreater(summary.clicks, 0)
        self.assertGreater(summary.roas, 0)

    def test_campaign_aggregation_classifies_signals(self) -> None:
        rows = [row.model_dump(mode="json") for row in generate_demo_rows(days=12)]
        campaigns = aggregate(rows, "campaign")

        self.assertGreaterEqual(len(campaigns), 4)
        self.assertTrue(any(campaign.status in {"winner", "waste", "monitor"} for campaign in campaigns))

    def test_creative_fatigue_returns_scores(self) -> None:
        rows = [row.model_dump(mode="json") for row in generate_demo_rows(days=20)]
        creatives = creative_fatigue(rows)

        self.assertTrue(creatives)
        self.assertTrue(all(creative.fatigue_score is not None for creative in creatives))

    def test_recommendations_generate_action_plan(self) -> None:
        rows = [row.model_dump(mode="json") for row in generate_demo_rows(days=20)]
        actions = generate_actions(1, rows)
        markdown = action_plan_markdown(actions)

        self.assertTrue(actions)
        self.assertIn("Daily Media Buying Action Plan", markdown)

    def test_csv_parser_infers_common_columns(self) -> None:
        content = (
            "Date,Platform,Campaign Name,Ad Set Name,Amount Spent,Impressions,Link Clicks,Purchases,Purchase Value\n"
            "2026-06-01,Meta,Demo Campaign,Audience A,100,10000,300,12,360\n"
        ).encode()

        rows, mapping = parse_csv(content)

        self.assertEqual(len(rows), 1)
        self.assertEqual(mapping["campaign"], "Campaign Name")
        self.assertEqual(rows[0].campaign, "Demo Campaign")


if __name__ == "__main__":
    unittest.main()

