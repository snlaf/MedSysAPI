from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Doctor, Department, Specialization
from ..schemas import doctor as doctor_schemas

router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.post("/", response_model=doctor_schemas.DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor(doctor: doctor_schemas.DoctorCreate, db: Session = Depends(get_db)):
    db_doctor = db.query(Doctor).filter(Doctor.email == doctor.email).first()
    if db_doctor:
        raise HTTPException(status_code=400, detail="Email already registered")

    if doctor.phone:
        existing_phone = db.query(Doctor).filter(Doctor.phone == doctor.phone).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="Phone number already registered")

    if doctor.doctor_id_code:
        existing_code = db.query(Doctor).filter(Doctor.doctor_id_code == doctor.doctor_id_code).first()
        if existing_code:
            raise HTTPException(status_code=400, detail="Doctor ID code already exists")

    db_doctor = Doctor(**doctor.model_dump())
    db.add(db_doctor)
    db.commit()
    db.refresh(db_doctor)
    return db_doctor


@router.get("/", response_model=List[doctor_schemas.DoctorResponse])
def get_doctors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    doctors = db.query(Doctor).offset(skip).limit(limit).all()
    return doctors


@router.get("/{doctor_id}", response_model=doctor_schemas.DoctorResponse)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.put("/{doctor_id}", response_model=doctor_schemas.DoctorResponse)
def update_doctor(doctor_id: int, doctor_update: doctor_schemas.DoctorUpdate, db: Session = Depends(get_db)):
    db_doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not db_doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    update_data = doctor_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_doctor, key, value)

    db.commit()
    db.refresh(db_doctor)
    return db_doctor


@router.delete("/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    db_doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not db_doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    db.delete(db_doctor)
    db.commit()
    return None


@router.get("/departments/", response_model=List[doctor_schemas.DepartmentResponse])
def get_departments(db: Session = Depends(get_db)):
    departments = db.query(Department).all()
    return departments


@router.get("/specializations/", response_model=List[doctor_schemas.SpecializationResponse])
def get_specializations(db: Session = Depends(get_db)):
    specializations = db.query(Specialization).all()
    return specializations