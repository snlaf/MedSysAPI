from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from ..models.enums import MeasurementTypeEnum


class MeasurementBase(BaseModel):
    patient_id: int
    measurement_type: MeasurementTypeEnum
    value: float = Field(..., gt=0)
    unit: Optional[str] = Field(None, max_length=20)
    recorded_at: datetime


class MeasurementCreate(MeasurementBase):
    pass


class MeasurementUpdate(BaseModel):
    value: Optional[float] = Field(None, gt=0)
    unit: Optional[str] = Field(None, max_length=20)
    recorded_at: Optional[datetime] = None


class MeasurementResponse(MeasurementBase):
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True