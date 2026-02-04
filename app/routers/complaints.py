from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Complaint, Patient, Symptom, ComplaintSymptom
from ..schemas import complaint as complaint_schemas

router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.post("/", response_model=complaint_schemas.ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(complaint: complaint_schemas.ComplaintCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == complaint.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db_complaint = Complaint(
        patient_id=complaint.patient_id,
        complaint_date=complaint.complaint_date,
        description=complaint.description
    )
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)

    for symptom_data in complaint.symptoms:
        symptom = db.query(Symptom).filter(Symptom.id == symptom_data.symptom_id).first()
        if not symptom:
            raise HTTPException(status_code=404, detail=f"Symptom with id {symptom_data.symptom_id} not found")

        db_complaint_symptom = ComplaintSymptom(
            complaint_id=db_complaint.id,
            symptom_id=symptom_data.symptom_id,
            severity=symptom_data.severity
        )
        db.add(db_complaint_symptom)

    db.commit()
    db.refresh(db_complaint)
    return db_complaint


@router.get("/", response_model=List[complaint_schemas.ComplaintResponse])
def get_complaints(patient_id: int = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(Complaint)

    if patient_id:
        query = query.filter(Complaint.patient_id == patient_id)

    complaints = query.offset(skip).limit(limit).all()
    return complaints


@router.get("/{complaint_id}", response_model=complaint_schemas.ComplaintResponse)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint


@router.put("/{complaint_id}", response_model=complaint_schemas.ComplaintResponse)
def update_complaint(complaint_id: int, complaint_update: complaint_schemas.ComplaintUpdate,
                     db: Session = Depends(get_db)):
    db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    update_data = complaint_update.model_dump(exclude_unset=True)

    if "symptoms" in update_data:
        symptoms_data = update_data.pop("symptoms")
        db.query(ComplaintSymptom).filter(ComplaintSymptom.complaint_id == complaint_id).delete()

        for symptom_data in symptoms_data:
            db_complaint_symptom = ComplaintSymptom(
                complaint_id=complaint_id,
                symptom_id=symptom_data.symptom_id,
                severity=symptom_data.severity
            )
            db.add(db_complaint_symptom)

    for key, value in update_data.items():
        setattr(db_complaint, key, value)

    db.commit()
    db.refresh(db_complaint)
    return db_complaint


@router.delete("/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(complaint_id: int, db: Session = Depends(get_db)):
    db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not db_complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    db.delete(db_complaint)
    db.commit()
    return None