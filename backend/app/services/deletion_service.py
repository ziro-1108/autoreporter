import shutil
from pathlib import Path

from app.core.config import settings
from app.models.repositories import AnalysisTypeRepository, ReportJobRepository


def _remove_storage_directory(target: Path) -> None:
    storage_root = settings.storage_root.resolve()
    resolved_target = target.resolve()
    if resolved_target == storage_root or storage_root not in resolved_target.parents:
        raise ValueError("허용되지 않은 Storage 삭제 경로입니다.")
    if resolved_target.exists():
        shutil.rmtree(resolved_target)


def delete_analysis_type(analysis_type_id: int) -> None:
    if not AnalysisTypeRepository.get(analysis_type_id):
        raise LookupError("분석 종류를 찾을 수 없습니다.")
    _remove_storage_directory(settings.storage_root / str(analysis_type_id))
    AnalysisTypeRepository.delete(analysis_type_id)


def delete_report_job(job_id: str) -> None:
    job = ReportJobRepository.get(job_id)
    if not job:
        raise LookupError("생성 작업을 찾을 수 없습니다.")
    if job["status"] == "processing":
        raise ValueError("처리 중인 작업은 완료된 뒤 삭제할 수 있습니다.")
    _remove_storage_directory(
        settings.storage_root / str(job["analysis_type_id"]) / job_id
    )
    ReportJobRepository.delete(job_id)
