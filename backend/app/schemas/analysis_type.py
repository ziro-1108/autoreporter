from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AnalysisTypeBase(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=300)
    transform_code: str = Field(min_length=10)
    report_code: Optional[str] = None


class AnalysisTypeCreate(AnalysisTypeBase):
    pass


class AnalysisTypeUpdate(AnalysisTypeBase):
    pass


class AnalysisTypeResponse(AnalysisTypeBase):
    id: int
    created_at: datetime
    updated_at: datetime
