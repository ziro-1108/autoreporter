import asyncio
import hashlib
import shutil
from pathlib import Path
from typing import Optional
from uuid import uuid4

import pandas as pd

from app.core.config import settings
from app.models.repositories import AnalysisTypeRepository, ReportJobRepository
from app.services.code_runner import compile_function


ANALYSIS_ITEMS = [
    ("pH", "", 8.5),
    ("탁도", "NTU", 0.5),
    ("총유기탄소", "mg/L", 5.0),
]


def public_storage_url(relative_path: Optional[str]) -> Optional[str]:
    return f"/storage/{relative_path.replace(chr(92), '/')}" if relative_path else None


def serialize_job(job: dict) -> dict:
    payload = dict(job)
    payload["excel_path"] = public_storage_url(job.get("excel_path"))
    payload["report_path"] = public_storage_url(job.get("report_path"))
    return payload


def create_job(analysis_type_id: int, request_numbers: list[str]) -> dict:
    analysis_type = AnalysisTypeRepository.get(analysis_type_id)
    if not analysis_type:
        raise LookupError("분석 종류를 찾을 수 없습니다.")
    job_id = uuid4().hex
    report_state = "processing" if analysis_type.get("report_code") else "unavailable"
    return ReportJobRepository.create(
        {
            "id": job_id,
            "analysis_type_id": analysis_type_id,
            "request_numbers": request_numbers,
            "status": "processing",
            "excel_state": "processing",
            "report_state": report_state,
        }
    )


def _load_request_dataframe_sync(request_number: str) -> pd.DataFrame:
    """동기 DB/SDK 연동 지점. 현재는 의뢰번호 기반 샘플 데이터를 생성합니다."""
    digest = hashlib.sha256(request_number.encode("utf-8")).digest()
    rows = []
    for index, (item, unit, limit) in enumerate(ANALYSIS_ITEMS, start=1):
        raw = digest[index] / 255
        measured = round(limit * (0.25 + raw), 2)
        rows.append(
            {
                "의뢰번호": request_number,
                "시료번호": f"S-{request_number[-4:]}-{index:02d}",
                "분석항목": item,
                "측정값": measured,
                "단위": unit,
                "기준값": limit,
            }
        )
    return pd.DataFrame(rows)


async def load_request_dataframe(request_number: str) -> pd.DataFrame:
    """동기 Raw Data 조회를 이벤트 루프 밖에서 실행합니다."""
    dataframe = await asyncio.to_thread(_load_request_dataframe_sync, request_number)
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(f"{request_number} Raw Data가 pandas DataFrame이 아닙니다.")
    return dataframe


async def load_request_dataframes(request_numbers: list[str]) -> list[pd.DataFrame]:
    """의뢰번호별 Raw Data를 제한된 동시성으로 조회합니다."""
    semaphore = asyncio.Semaphore(settings.raw_data_max_concurrency)

    async def load_one(request_number: str) -> pd.DataFrame:
        async with semaphore:
            return await load_request_dataframe(request_number)

    return list(await asyncio.gather(*(load_one(number) for number in request_numbers)))


def _job_directory(analysis_type_id: int, job_id: str) -> Path:
    path = settings.storage_root / str(analysis_type_id) / job_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def _relative(path: Path) -> str:
    return str(path.relative_to(settings.storage_root))


def _recalculate_status(job_id: str) -> None:
    job = ReportJobRepository.get(job_id)
    states = [job["excel_state"], job["report_state"]]
    active_states = [state for state in states if state != "unavailable"]
    if any(state == "processing" for state in active_states):
        status = "processing"
    elif all(state == "ready" for state in active_states):
        status = "success"
    elif any(state == "ready" for state in active_states):
        status = "partial_error"
    else:
        status = "error"
    ReportJobRepository.update(job_id, status=status)


def _mark_raw_data_error(job_id: str, has_report: bool, exc: Exception) -> None:
    message = f"Raw Data 조회 실패: {str(exc)[:450]}"
    fields = {
        "status": "error",
        "excel_state": "error",
        "excel_error": message,
    }
    if has_report:
        fields.update({"report_state": "error", "report_error": message})
    ReportJobRepository.update(job_id, **fields)


def _generate_report_files(job: dict, analysis_type: dict, raw_df: pd.DataFrame) -> None:
    """pandas 변환과 파일 I/O를 수행하며, async 이벤트 루프 밖에서 호출됩니다."""
    job_id = job["id"]
    ReportJobRepository.update(job_id, sample_count=len(raw_df))
    job_dir = _job_directory(job["analysis_type_id"], job_id)

    try:
        transform = compile_function(analysis_type["transform_code"], "transform")
        transformed_df = transform(raw_df.copy())
        if not isinstance(transformed_df, pd.DataFrame):
            raise TypeError("transform 함수는 pandas DataFrame을 반환해야 합니다.")
        excel_dir = job_dir / "excel"
        excel_dir.mkdir(parents=True, exist_ok=True)
        excel_path = excel_dir / "analysis.xlsx"
        transformed_df.to_excel(excel_path, index=False)
        ReportJobRepository.update(
            job_id,
            excel_state="ready",
            excel_path=_relative(excel_path),
            excel_error=None,
        )
    except Exception as exc:
        ReportJobRepository.update(
            job_id, excel_state="error", excel_error=str(exc)[:500]
        )

    if analysis_type.get("report_code"):
        try:
            report = compile_function(analysis_type["report_code"], "report")
            html = report(raw_df.copy())
            if not isinstance(html, str) or "<" not in html:
                raise TypeError("report 함수는 HTML 문자열을 반환해야 합니다.")
            report_dir = job_dir / "report"
            report_dir.mkdir(parents=True, exist_ok=True)
            report_path = report_dir / "report.html"
            report_path.write_text(html, encoding="utf-8")
            ReportJobRepository.update(
                job_id,
                report_state="ready",
                report_path=_relative(report_path),
                report_error=None,
            )
        except Exception as exc:
            ReportJobRepository.update(
                job_id, report_state="error", report_error=str(exc)[:500]
            )
    _recalculate_status(job_id)


async def process_report_job(job_id: str) -> None:
    job = await asyncio.to_thread(ReportJobRepository.get, job_id)
    if not job:
        return
    analysis_type = await asyncio.to_thread(
        AnalysisTypeRepository.get, job["analysis_type_id"]
    )
    if not analysis_type:
        await asyncio.to_thread(
            ReportJobRepository.update,
            job_id,
            status="error",
            excel_state="error",
            report_state="error",
            excel_error="분석 종류가 삭제되었습니다.",
            report_error="분석 종류가 삭제되었습니다.",
        )
        return

    try:
        raw_frames = await load_request_dataframes(job["request_numbers"])
        raw_df = await asyncio.to_thread(pd.concat, raw_frames, ignore_index=True)
    except Exception as exc:
        await asyncio.to_thread(
            _mark_raw_data_error,
            job_id,
            bool(analysis_type.get("report_code")),
            exc,
        )
        return

    await asyncio.to_thread(_generate_report_files, job, analysis_type, raw_df)


def save_uploaded_file(job_id: str, kind: str, source, filename: str) -> dict:
    job = ReportJobRepository.get(job_id)
    if not job:
        raise LookupError("생성 작업을 찾을 수 없습니다.")
    extension = Path(filename or "").suffix.lower()
    allowed = {"excel": {".xlsx", ".xls"}, "report": {".html", ".htm"}}
    if extension not in allowed[kind]:
        expected = "Excel(.xlsx, .xls)" if kind == "excel" else "HTML(.html, .htm)"
        raise ValueError(f"{expected} 파일만 업로드할 수 있습니다.")

    destination_dir = _job_directory(job["analysis_type_id"], job_id) / kind
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / ("analysis" + extension if kind == "excel" else "report" + extension)
    with destination.open("wb") as output:
        shutil.copyfileobj(source, output)
    state_field = f"{kind}_state"
    path_field = f"{kind}_path"
    error_field = f"{kind}_error"
    ReportJobRepository.update(
        job_id,
        **{state_field: "ready", path_field: _relative(destination), error_field: None},
    )
    _recalculate_status(job_id)
    return ReportJobRepository.get(job_id)
