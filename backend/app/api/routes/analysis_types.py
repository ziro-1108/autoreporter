import sqlite3

from fastapi import APIRouter, HTTPException, Response, status

from app.models.repositories import AnalysisTypeRepository
from app.schemas.analysis_type import (
    AnalysisTypeCreate,
    AnalysisTypeResponse,
    AnalysisTypeUpdate,
)
from app.services.code_runner import CodeValidationError, validate_analysis_code
from app.services.deletion_service import delete_analysis_type


router = APIRouter(prefix="/analysis-types", tags=["analysis-types"])


def _payload(model) -> dict:
    return model.model_dump() if hasattr(model, "model_dump") else model.dict()


@router.get("", response_model=list[AnalysisTypeResponse])
def list_analysis_types():
    return AnalysisTypeRepository.list_all()


@router.get("/{analysis_type_id}", response_model=AnalysisTypeResponse)
def get_analysis_type(analysis_type_id: int):
    analysis_type = AnalysisTypeRepository.get(analysis_type_id)
    if not analysis_type:
        raise HTTPException(status_code=404, detail="분석 종류를 찾을 수 없습니다.")
    return analysis_type


@router.post("", response_model=AnalysisTypeResponse, status_code=status.HTTP_201_CREATED)
def create_analysis_type(payload: AnalysisTypeCreate):
    data = _payload(payload)
    try:
        validate_analysis_code(data["transform_code"], data.get("report_code"))
        return AnalysisTypeRepository.create(data)
    except CodeValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="같은 이름의 분석 종류가 이미 있습니다.") from exc


@router.put("/{analysis_type_id}", response_model=AnalysisTypeResponse)
def update_analysis_type(analysis_type_id: int, payload: AnalysisTypeUpdate):
    data = _payload(payload)
    try:
        validate_analysis_code(data["transform_code"], data.get("report_code"))
        updated = AnalysisTypeRepository.update(analysis_type_id, data)
        if not updated:
            raise HTTPException(status_code=404, detail="분석 종류를 찾을 수 없습니다.")
        return updated
    except CodeValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="같은 이름의 분석 종류가 이미 있습니다.") from exc


@router.delete("/{analysis_type_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_analysis_type(analysis_type_id: int):
    try:
        delete_analysis_type(analysis_type_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
