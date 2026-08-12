import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator

from app.core.config import settings


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS analysis_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL DEFAULT '',
                transform_code TEXT NOT NULL,
                report_code TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS report_jobs (
                id TEXT PRIMARY KEY,
                analysis_type_id INTEGER NOT NULL,
                request_numbers TEXT NOT NULL,
                sample_count INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL,
                excel_state TEXT NOT NULL,
                report_state TEXT NOT NULL,
                excel_path TEXT,
                report_path TEXT,
                excel_error TEXT,
                report_error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (analysis_type_id) REFERENCES analysis_types(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_jobs_analysis_type
            ON report_jobs(analysis_type_id, created_at DESC);

            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )


DEFAULT_TRANSFORM_CODE = '''def transform(df):
    result = df.copy()
    result["판정"] = result.apply(
        lambda row: "적합" if row["측정값"] <= row["기준값"] else "확인 필요",
        axis=1,
    )
    return result
'''


DEFAULT_REPORT_CODE = '''def report(df):
    rows = "".join(
        f"<tr><td>{row['의뢰번호']}</td><td>{row['시료번호']}</td><td>{row['분석항목']}</td><td>{row['측정값']} {row['단위']}</td></tr>"
        for _, row in df.iterrows()
    )
    return f"""<!doctype html>
<html lang='ko'><head><meta charset='utf-8'><title>분석 레포트</title>
<style>body{{font-family:Arial,sans-serif;margin:48px;color:#172033}}h1{{font-size:28px}}table{{border-collapse:collapse;width:100%;margin-top:24px}}th,td{{border-bottom:1px solid #dfe4ea;padding:12px;text-align:left}}th{{background:#f4f6f8}}</style>
</head><body><h1>분석 결과 레포트</h1><p>총 {len(df)}개의 분석 결과입니다.</p>
<table><thead><tr><th>의뢰번호</th><th>시료번호</th><th>분석항목</th><th>측정 결과</th></tr></thead><tbody>{rows}</tbody></table></body></html>"""
'''


def seed_analysis_types() -> None:
    now = utc_now()
    seeds = [
        (
            "수질 정기 분석",
            "원수 및 정수 시료의 주요 수질 지표를 분석합니다.",
            DEFAULT_TRANSFORM_CODE,
            DEFAULT_REPORT_CODE,
        ),
        (
            "식품 미생물 검사",
            "식품 시료의 미생물 검사 결과를 Excel로 정리합니다.",
            DEFAULT_TRANSFORM_CODE,
            None,
        ),
        (
            "중금속 정량 분석",
            "시료별 중금속 정량 결과와 기준 초과 여부를 제공합니다.",
            DEFAULT_TRANSFORM_CODE,
            DEFAULT_REPORT_CODE,
        ),
    ]
    with get_connection() as connection:
        seeded = connection.execute(
            "SELECT value FROM app_meta WHERE key = 'demo_seeded'"
        ).fetchone()
        if seeded:
            return
        count = connection.execute("SELECT COUNT(*) FROM analysis_types").fetchone()[0]
        if not count:
            connection.executemany(
                """
                INSERT INTO analysis_types
                    (name, description, transform_code, report_code, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [(*seed, now, now) for seed in seeds],
            )
        connection.execute(
            "INSERT INTO app_meta (key, value) VALUES ('demo_seeded', '1')"
        )
