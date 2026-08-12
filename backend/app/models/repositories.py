import json
from typing import Any, Optional

from app.db.database import get_connection, utc_now


def _row_to_dict(row: Any) -> Optional[dict]:
    return dict(row) if row else None


class AnalysisTypeRepository:
    @staticmethod
    def list_all() -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                "SELECT * FROM analysis_types ORDER BY created_at ASC"
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get(analysis_type_id: int) -> Optional[dict]:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM analysis_types WHERE id = ?", (analysis_type_id,)
            ).fetchone()
        return _row_to_dict(row)

    @staticmethod
    def create(data: dict) -> dict:
        now = utc_now()
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO analysis_types
                    (name, description, transform_code, report_code, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    data["name"].strip(),
                    data.get("description", "").strip(),
                    data["transform_code"],
                    data.get("report_code") or None,
                    now,
                    now,
                ),
            )
            analysis_type_id = cursor.lastrowid
        return AnalysisTypeRepository.get(analysis_type_id)

    @staticmethod
    def update(analysis_type_id: int, data: dict) -> Optional[dict]:
        existing = AnalysisTypeRepository.get(analysis_type_id)
        if not existing:
            return None
        merged = {**existing, **data, "updated_at": utc_now()}
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE analysis_types
                SET name = ?, description = ?, transform_code = ?, report_code = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    merged["name"].strip(),
                    merged.get("description", "").strip(),
                    merged["transform_code"],
                    merged.get("report_code") or None,
                    merged["updated_at"],
                    analysis_type_id,
                ),
            )
        return AnalysisTypeRepository.get(analysis_type_id)

    @staticmethod
    def delete(analysis_type_id: int) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM analysis_types WHERE id = ?", (analysis_type_id,)
            )
        return cursor.rowcount > 0


class ReportJobRepository:
    @staticmethod
    def _deserialize(row: Any) -> Optional[dict]:
        result = _row_to_dict(row)
        if result:
            result["request_numbers"] = json.loads(result["request_numbers"])
        return result

    @staticmethod
    def list_for_analysis(analysis_type_id: int) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM report_jobs
                WHERE analysis_type_id = ?
                ORDER BY created_at DESC
                """,
                (analysis_type_id,),
            ).fetchall()
        return [ReportJobRepository._deserialize(row) for row in rows]

    @staticmethod
    def get(job_id: str) -> Optional[dict]:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM report_jobs WHERE id = ?", (job_id,)
            ).fetchone()
        return ReportJobRepository._deserialize(row)

    @staticmethod
    def create(data: dict) -> dict:
        now = utc_now()
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO report_jobs (
                    id, analysis_type_id, request_numbers, sample_count, status,
                    excel_state, report_state, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["id"],
                    data["analysis_type_id"],
                    json.dumps(data["request_numbers"], ensure_ascii=False),
                    data.get("sample_count", 0),
                    data.get("status", "processing"),
                    data.get("excel_state", "processing"),
                    data.get("report_state", "processing"),
                    now,
                    now,
                ),
            )
        return ReportJobRepository.get(data["id"])

    @staticmethod
    def update(job_id: str, **fields: Any) -> Optional[dict]:
        if not fields:
            return ReportJobRepository.get(job_id)
        fields["updated_at"] = utc_now()
        columns = ", ".join(f"{key} = ?" for key in fields)
        values = list(fields.values()) + [job_id]
        with get_connection() as connection:
            connection.execute(
                f"UPDATE report_jobs SET {columns} WHERE id = ?", values
            )
        return ReportJobRepository.get(job_id)

    @staticmethod
    def delete(job_id: str) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM report_jobs WHERE id = ?", (job_id,)
            )
        return cursor.rowcount > 0
