from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator


REQUEST_NUMBER_PATTERN = r"^N\d{8}_\d{4}$"


class ReportCreate(BaseModel):
    analysis_type_id: int
    request_numbers: list[str] = Field(min_items=1, max_items=20)

    @validator("request_numbers")
    def validate_request_numbers(cls, value: list[str]) -> list[str]:
        import re

        normalized = [item.strip().upper() for item in value]
        invalid = [item for item in normalized if not re.match(REQUEST_NUMBER_PATTERN, item)]
        if invalid:
            raise ValueError("의뢰번호는 NYYYYMMDD_0000 형식이어야 합니다.")
        if len(set(normalized)) != len(normalized):
            raise ValueError("중복된 의뢰번호가 있습니다.")
        return normalized


class ReportResponse(BaseModel):
    id: str
    analysis_type_id: int
    request_numbers: list[str]
    sample_count: int
    status: str
    excel_state: str
    report_state: str
    excel_path: Optional[str] = None
    report_path: Optional[str] = None
    excel_error: Optional[str] = None
    report_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime
