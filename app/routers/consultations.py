from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Consultation, Patient, Doctor, ConsultationType
from ..schemas import consultation as consultation_schemas
from ..models.enums import StatusEnum

router = APIRouter(prefix="/consultations", tags=["Consultations"])


@router.post("/", response_model=consultation_schemas.ConsultationResponse, status_code=status.HTTP_201_CREATED)
def create_consultation(consultation: consultation_schemas.ConsultationCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == consultation.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    doctor = db.query(Doctor).filter(Doctor.id == consultation.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    consultation_type = db.query(ConsultationType).filter(
        ConsultationType.id == consultation.consultation_type_id).first()
    if not consultation_type:
        raise HTTPException(status_code=404, detail="Consultation type not found")

    db_consultation = Consultation(**consultation.model_dump())
    db.add(db_consultation)
    db.commit()
    db.refresh(db_consultation)
    return db_consultation


@router.get("/", response_model=List[consultation_schemas.ConsultationResponse])
def get_consultations(patient_id: int = None, doctor_id: int = None, status: StatusEnum = None, skip: int = 0,
                      limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(Consultation)

    if patient_id:
        query = query.filter(Consultation.patient_id == patient_id)

    if doctor_id:
        query = query.filter(Consultation.doctor_id == doctor_id)

    if status:
        query = query.filter(Consultation.status == status)

    consultations = query.offset(skip).limit(limit).all()
    return consultations


@router.get("/{consultation_id}", response_model=consultation_schemas.ConsultationResponse)
def get_consultation(consultation_id: int, db: Session = Depends(get_db)):
    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return consultation


@router.put("/{consultation_id}", response_model=consultation_schemas.ConsultationResponse)
def update_consultation(consultation_id: int, consultation_update: consultation_schemas.ConsultationUpdate,
                        db: Session = Depends(get_db)):
    db_consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not db_consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")

    update_data = consultation_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_consultation, key, value)

    db.commit()
    db.refresh(db_consultation)
    return db_consultation


@router.delete("/{consultation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_consultation(consultation_id: int, db: Session = Depends(get_db)):
    db_consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not db_consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")

    db.delete(db_consultation)
    db.commit()
    return None