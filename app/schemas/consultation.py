from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from ..models.enums import StatusEnum


class ConsultationTypeBase(BaseModel):
    name: str = Field(..., max_length=100)


class ConsultationTypeCreate(ConsultationTypeBase):
    pass


class ConsultationTypeResponse(ConsultationTypeBase):
    id: int

    class Config:
        from_attributes = True


class ConsultationBase(BaseModel):
    patient_id: int
    doctor_id: int
    consultation_type_id: int
    consultation_date: datetime
    duration_minutes: Optional[int] = Field(None, gt=0)
    notes: Optional[str] = Field(None, max_length=2000)
    status: StatusEnum = StatusEnum.active


class ConsultationCreate(ConsultationBase):
    pass


class ConsultationUpdate(BaseModel):
    doctor_id: Optional[int] = None
    consultation_type_id: Optional[int] = None
    consultation_date: Optional[datetime] = None
    duration_minutes: Optional[int] = Field(None, gt=0)
    notes: Optional[str] = Field(None, max_length=2000)
    status: Optional[StatusEnum] = None


class ConsultationResponse(ConsultationBase):
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True