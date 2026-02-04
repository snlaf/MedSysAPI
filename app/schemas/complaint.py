from pydantic import BaseModel, Field
from datetime import date
from typing import List, Optional


class SymptomBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    category_id: int


class SymptomCreate(SymptomBase):
    pass


class SymptomResponse(SymptomBase):
    id: int

    class Config:
        from_attributes = True


class ComplaintSymptomBase(BaseModel):
    symptom_id: int
    severity: Optional[str] = Field(None, max_length=50)


class ComplaintBase(BaseModel):
    patient_id: int
    complaint_date: date
    description: Optional[str] = Field(None, max_length=1000)


class ComplaintCreate(ComplaintBase):
    symptoms: List[ComplaintSymptomBase]


class ComplaintUpdate(BaseModel):
    complaint_date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=1000)
    symptoms: Optional[List[ComplaintSymptomBase]] = None


class ComplaintResponse(ComplaintBase):
    id: int
    created_at: str
    updated_at: str
    symptoms: List[ComplaintSymptomBase]

    class Config:
        from_attributes = True