from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional, List
from ..models.enums import GenderEnum


class PatientBase(BaseModel):
    surname: str = Field(..., max_length=50)
    name: str = Field(..., max_length=50)
    patronim: Optional[str] = Field(None, max_length=50)
    gender: GenderEnum
    birth_date: date
    city: Optional[str] = Field(None, max_length=100)
    street: Optional[str] = Field(None, max_length=100)
    building: Optional[str] = Field(None, max_length=20)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    height: Optional[float] = None
    weight: Optional[float] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    surname: Optional[str] = Field(None, max_length=50)
    name: Optional[str] = Field(None, max_length=50)
    patronim: Optional[str] = Field(None, max_length=50)
    gender: Optional[GenderEnum] = None
    birth_date: Optional[date] = None
    city: Optional[str] = Field(None, max_length=100)
    street: Optional[str] = Field(None, max_length=100)
    building: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    height: Optional[float] = None
    weight: Optional[float] = None


class PatientResponse(PatientBase):
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True