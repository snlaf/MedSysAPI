from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Patient
from ..schemas import patient as patient_schemas
from ..services import analytics as analytics_service

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("/", response_model=patient_schemas.PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(patient: patient_schemas.PatientCreate, db: Session = Depends(get_db)):
    db_patient = db.query(Patient).filter(Patient.email == patient.email).first()
    if db_patient:
        raise HTTPException(status_code=400, detail="Email already registered")

    if patient.phone:
        existing_phone = db.query(Patient).filter(Patient.phone == patient.phone).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="Phone number already registered")

    db_patient = Patient(**patient.model_dump())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


@router.get("/", response_model=List[patient_schemas.PatientResponse])
def get_patients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    patients = db.query(Patient).offset(skip).limit(limit).all()
    return patients


@router.get("/{patient_id}", response_model=patient_schemas.PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.put("/{patient_id}", response_model=patient_schemas.PatientResponse)
def update_patient(patient_id: int, patient_update: patient_schemas.PatientUpdate, db: Session = Depends(get_db)):
    db_patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    update_data = patient_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_patient, key, value)

    db.commit()
    db.refresh(db_patient)
    return db_patient


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    db_patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db.delete(db_patient)
    db.commit()
    return None


@router.get("/{patient_id}/statistics")
def get_patient_statistics(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    stats = analytics_service.get_patient_statistics(db, patient_id)
    adherence = analytics_service.get_treatment_adherence(db, patient_id)
    glucose_trend = analytics_service.get_glucose_trend(db, patient_id)

    return {
        "patient_id": patient_id,
        "statistics": stats,
        "treatment_adherence": adherence,
        "glucose_trend": glucose_trend
    }