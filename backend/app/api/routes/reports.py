from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Response, UploadFile, status

from app.models.repositories import AnalysisTypeRepository, ReportJobRepository
from app.schemas.report import ReportCreate, ReportResponse
from app.services.report_service import (
    create_job,
    process_report_job,
    save_uploaded_file,
    serialize_job,
)
from app.services.deletion_service import delete_report_job


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=list[ReportResponse])
def list_reports(analysis_type_id: int):
    if not AnalysisTypeRepository.get(analysis_type_id):
        raise HTTPException(status_code=404, detail="분석 종류를 찾을 수 없습니다.")
    return [serialize_job(job) for job in ReportJobRepository.list_for_analysis(analysis_type_id)]


@router.get("/{job_id}", response_model=ReportResponse)
def get_report(job_id: str):
    job = ReportJobRepository.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="생성 작업을 찾을 수 없습니다.")
    return serialize_job(job)


@router.post("", response_model=ReportResponse, status_code=status.HTTP_202_ACCEPTED)
def generate_report(payload: ReportCreate, background_tasks: BackgroundTasks):
    try:
        job = create_job(payload.analysis_type_id, payload.request_numbers)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    background_tasks.add_task(process_report_job, job["id"])
    return serialize_job(job)


@router.post("/{job_id}/files/{kind}", response_model=ReportResponse)
def upload_generated_file(job_id: str, kind: str, file: UploadFile = File(...)):
    if kind not in {"excel", "report"}:
        raise HTTPException(status_code=404, detail="지원하지 않는 파일 종류입니다.")
    try:
        job = save_uploaded_file(job_id, kind, file.file, file.filename or "")
        return serialize_job(job)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_report(job_id: str):
    try:
        delete_report_job(job_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
