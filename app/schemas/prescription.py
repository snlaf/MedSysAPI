from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from ..models.enums import StatusEnum


class PrescriptionBase(BaseModel):
    patient_id: int
    doctor_id: int
    medication_name: str = Field(..., max_length=200)
    quantity: float = Field(..., gt=0)
    dose_unit: str = Field(..., max_length=50)
    frequency: str = Field(..., max_length=100)
    duration_days: int = Field(..., gt=0)
    start_date: date
    end_date: Optional[date] = None
    instructions: Optional[str] = Field(None, max_length=500)
    status: StatusEnum = StatusEnum.active


class PrescriptionCreate(PrescriptionBase):
    pass


class PrescriptionUpdate(BaseModel):
    medication_name: Optional[str] = Field(None, max_length=200)
    quantity: Optional[float] = Field(None, gt=0)
    dose_unit: Optional[str] = Field(None, max_length=50)
    frequency: Optional[str] = Field(None, max_length=100)
    duration_days: Optional[int] = Field(None, gt=0)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    instructions: Optional[str] = Field(None, max_length=500)
    status: Optional[StatusEnum] = None


class PrescriptionResponse(PrescriptionBase):
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True