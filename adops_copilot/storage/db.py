from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from adops_copilot.core.schemas import ActionCard, CampaignRow, Dataset, GeneratedAsset


def default_db_path() -> Path:
    configured = os.getenv("ADOPS_COPILOT_DB")
    if configured:
        return Path(configured)
    return Path.cwd() / "data" / "adops_copilot.db"


@contextmanager
def connect(db_path: str | Path | None = None):
    path = Path(db_path) if db_path else default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: str | Path | None = None) -> None:
    with connect(db_path) as conn:
        conn.executescript(
            """
            create table if not exists datasets (
                id integer primary key autoincrement,
                name text not null,
                source_filename text,
                created_at text not null,
                row_count integer not null default 0,
                notes text
            );

            create table if not exists campaign_rows (
                id integer primary key autoincrement,
                dataset_id integer not null references datasets(id) on delete cascade,
                date text not null,
                platform text not null,
                account text not null,
                campaign text not null,
                adset text not null,
                ad text not null,
                creative text not null,
                angle text not null,
                spend real not null default 0,
                impressions integer not null default 0,
                clicks integer not null default 0,
                conversions real not null default 0,
                revenue real not null default 0,
                landing_page text,
                country text,
                device text,
                raw_json text not null default '{}'
            );

            create table if not exists action_cards (
                id integer primary key autoincrement,
                dataset_id integer not null references datasets(id) on delete cascade,
                action_type text not null,
                title text not null,
                target_type text not null,
                target_name text not null,
                platform text,
                severity text not null,
                confidence real not null,
                reason text not null,
                evidence_json text not null default '{}',
                suggested_next_step text not null,
                expected_impact text,
                estimated_impact real,
                priority integer not null default 3,
                risk text,
                effort text not null default 'medium',
                status text not null default 'open',
                created_at text not null
            );

            create table if not exists generated_assets (
                id integer primary key autoincrement,
                dataset_id integer not null references datasets(id) on delete cascade,
                source_action_id integer references action_cards(id) on delete set null,
                asset_type text not null,
                prompt text not null,
                content text not null,
                created_at text not null
            );
            """
        )
        _ensure_column(conn, "action_cards", "estimated_impact", "real")
        _ensure_column(conn, "action_cards", "priority", "integer not null default 3")
        _ensure_column(conn, "action_cards", "risk", "text")
        _ensure_column(conn, "action_cards", "effort", "text not null default 'medium'")


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
    columns = {row["name"] for row in conn.execute(f"pragma table_info({table})")}
    if column not in columns:
        conn.execute(f"alter table {table} add column {column} {ddl}")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_dataset(
    name: str,
    rows: Iterable[CampaignRow],
    source_filename: str | None = None,
    notes: str | None = None,
    db_path: str | Path | None = None,
) -> Dataset:
    row_list = list(rows)
    init_db(db_path)
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            insert into datasets (name, source_filename, created_at, row_count, notes)
            values (?, ?, ?, ?, ?)
            """,
            (name, source_filename, utc_now(), len(row_list), notes),
        )
        dataset_id = int(cursor.lastrowid)
        conn.executemany(
            """
            insert into campaign_rows (
                dataset_id, date, platform, account, campaign, adset, ad, creative,
                angle, spend, impressions, clicks, conversions, revenue, landing_page,
                country, device, raw_json
            )
            values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    dataset_id,
                    row.date.isoformat(),
                    row.platform,
                    row.account,
                    row.campaign,
                    row.adset,
                    row.ad,
                    row.creative,
                    row.angle,
                    row.spend,
                    row.impressions,
                    row.clicks,
                    row.conversions,
                    row.revenue,
                    row.landing_page,
                    row.country,
                    row.device,
                    json.dumps(row.raw_json, ensure_ascii=True),
                )
                for row in row_list
            ],
        )
    return get_dataset(dataset_id, db_path=db_path)


def list_datasets(db_path: str | Path | None = None) -> list[Dataset]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute("select * from datasets order by created_at desc").fetchall()
    return [Dataset(**dict(row)) for row in rows]


def get_dataset_by_name(name: str, db_path: str | Path | None = None) -> Dataset | None:
    init_db(db_path)
    with connect(db_path) as conn:
        row = conn.execute("select * from datasets where name = ? order by id desc limit 1", (name,)).fetchone()
    return Dataset(**dict(row)) if row else None


def get_dataset(dataset_id: int, db_path: str | Path | None = None) -> Dataset:
    init_db(db_path)
    with connect(db_path) as conn:
        row = conn.execute("select * from datasets where id = ?", (dataset_id,)).fetchone()
    if not row:
        raise ValueError(f"Dataset {dataset_id} not found")
    return Dataset(**dict(row))


def get_rows(dataset_id: int, db_path: str | Path | None = None) -> list[dict[str, Any]]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            "select * from campaign_rows where dataset_id = ? order by date asc, campaign asc",
            (dataset_id,),
        ).fetchall()
    result: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["raw_json"] = json.loads(item.get("raw_json") or "{}")
        result.append(item)
    return result


def get_data_profile(dataset_id: int, db_path: str | Path | None = None) -> dict[str, Any]:
    init_db(db_path)
    with connect(db_path) as conn:
        row = conn.execute(
            """
            select
                count(*) as row_count,
                min(date) as first_date,
                max(date) as last_date,
                count(distinct platform) as platforms,
                count(distinct campaign) as campaigns,
                count(distinct adset) as adsets,
                count(distinct ad) as ads,
                count(distinct creative) as creatives,
                count(distinct angle) as angles,
                count(distinct landing_page) as landing_pages,
                count(distinct country) as countries,
                count(distinct device) as devices
            from campaign_rows
            where dataset_id = ?
            """,
            (dataset_id,),
        ).fetchone()
    return dict(row) if row else {}


def replace_actions(dataset_id: int, actions: list[ActionCard], db_path: str | Path | None = None) -> list[ActionCard]:
    init_db(db_path)
    with connect(db_path) as conn:
        conn.execute("delete from action_cards where dataset_id = ?", (dataset_id,))
        saved: list[ActionCard] = []
        for action in actions:
            cursor = conn.execute(
                """
                insert into action_cards (
                    dataset_id, action_type, title, target_type, target_name, platform,
                    severity, confidence, reason, evidence_json, suggested_next_step,
                    expected_impact, estimated_impact, priority, risk, effort, status, created_at
                )
                values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dataset_id,
                    action.action_type,
                    action.title,
                    action.target_type,
                    action.target_name,
                    action.platform,
                    action.severity,
                    action.confidence,
                    action.reason,
                    json.dumps(action.evidence, ensure_ascii=True),
                    action.suggested_next_step,
                    action.expected_impact,
                    action.estimated_impact,
                    action.priority,
                    action.risk,
                    action.effort,
                    action.status,
                    utc_now(),
                ),
            )
            saved.append(action.model_copy(update={"id": int(cursor.lastrowid)}))
    return list_actions(dataset_id, db_path=db_path)


def list_actions(dataset_id: int, db_path: str | Path | None = None) -> list[ActionCard]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            "select * from action_cards where dataset_id = ? order by priority asc, severity desc, confidence desc, id asc",
            (dataset_id,),
        ).fetchall()
    actions: list[ActionCard] = []
    for row in rows:
        item = dict(row)
        item["evidence"] = json.loads(item.pop("evidence_json") or "{}")
        actions.append(ActionCard(**item))
    return actions


def update_action_status(action_id: int, status: str, db_path: str | Path | None = None) -> ActionCard:
    init_db(db_path)
    with connect(db_path) as conn:
        conn.execute("update action_cards set status = ? where id = ?", (status, action_id))
        row = conn.execute("select * from action_cards where id = ?", (action_id,)).fetchone()
    if not row:
        raise ValueError(f"Action {action_id} not found")
    item = dict(row)
    item["evidence"] = json.loads(item.pop("evidence_json") or "{}")
    return ActionCard(**item)


def save_asset(asset: GeneratedAsset, db_path: str | Path | None = None) -> GeneratedAsset:
    init_db(db_path)
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            insert into generated_assets (
                dataset_id, source_action_id, asset_type, prompt, content, created_at
            )
            values (?, ?, ?, ?, ?, ?)
            """,
            (
                asset.dataset_id,
                asset.source_action_id,
                asset.asset_type,
                asset.prompt,
                asset.content,
                utc_now(),
            ),
        )
    return asset.model_copy(update={"id": int(cursor.lastrowid)})
