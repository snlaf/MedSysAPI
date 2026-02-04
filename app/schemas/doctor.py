from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from ..models.enums import GenderEnum


class DepartmentBase(BaseModel):
    name: str = Field(..., max_length=100)


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentResponse(DepartmentBase):
    id: int

    class Config:
        from_attributes = True


class SpecializationBase(BaseModel):
    name: str = Field(..., max_length=100)


class SpecializationCreate(SpecializationBase):
    pass


class SpecializationResponse(SpecializationBase):
    id: int

    class Config:
        from_attributes = True


class DoctorBase(BaseModel):
    surname: str = Field(..., max_length=50)
    name: str = Field(..., max_length=50)
    patronim: Optional[str] = Field(None, max_length=50)
    gender: GenderEnum
    specialization_id: int
    department_id: int
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    doctor_id_code: str = Field(..., max_length=20)


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    surname: Optional[str] = Field(None, max_length=50)
    name: Optional[str] = Field(None, max_length=50)
    patronim: Optional[str] = Field(None, max_length=50)
    gender: Optional[GenderEnum] = None
    specialization_id: Optional[int] = None
    department_id: Optional[int] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    doctor_id_code: Optional[str] = Field(None, max_length=20)


class DoctorResponse(DoctorBase):
    id: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True