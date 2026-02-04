from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Prescription, Patient, Doctor
from ..schemas import prescription as prescription_schemas
from ..models.enums import StatusEnum

router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])


@router.post("/", response_model=prescription_schemas.PrescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_prescription(prescription: prescription_schemas.PrescriptionCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == prescription.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    doctor = db.query(Doctor).filter(Doctor.id == prescription.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    db_prescription = Prescription(**prescription.model_dump())
    db.add(db_prescription)
    db.commit()
    db.refresh(db_prescription)
    return db_prescription


@router.get("/", response_model=List[prescription_schemas.PrescriptionResponse])
def get_prescriptions(patient_id: int = None, doctor_id: int = None, status: StatusEnum = None, skip: int = 0,
                      limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(Prescription)

    if patient_id:
        query = query.filter(Prescription.patient_id == patient_id)

    if doctor_id:
        query = query.filter(Prescription.doctor_id == doctor_id)

    if status:
        query = query.filter(Prescription.status == status)

    prescriptions = query.offset(skip).limit(limit).all()
    return prescriptions


@router.get("/{prescription_id}", response_model=prescription_schemas.PrescriptionResponse)
def get_prescription(prescription_id: int, db: Session = Depends(get_db)):
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    return prescription


@router.put("/{prescription_id}", response_model=prescription_schemas.PrescriptionResponse)
def update_prescription(prescription_id: int, prescription_update: prescription_schemas.PrescriptionUpdate,
                        db: Session = Depends(get_db)):
    db_prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not db_prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")

    update_data = prescription_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_prescription, key, value)

    db.commit()
    db.refresh(db_prescription)
    return db_prescription


@router.delete("/{prescription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prescription(prescription_id: int, db: Session = Depends(get_db)):
    db_prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not db_prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")

    db.delete(db_prescription)
    db.commit()
    return None