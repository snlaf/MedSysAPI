from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import analytics as analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/patient/{patient_id}/statistics")
def get_patient_statistics(patient_id: int, db: Session = Depends(get_db)):
    stats = analytics_service.get_patient_statistics(db, patient_id)
    adherence = analytics_service.get_treatment_adherence(db, patient_id)
    glucose_trend = analytics_service.get_glucose_trend(db, patient_id)

    return {
        "patient_id": patient_id,
        "statistics": stats,
        "treatment_adherence": adherence,
        "glucose_trend": glucose_trend
    }


@router.get("/patient/{patient_id}/adherence")
def get_treatment_adherence(patient_id: int, db: Session = Depends(get_db)):
    adherence = analytics_service.get_treatment_adherence(db, patient_id)
    return {"patient_id": patient_id, "adherence_rate": adherence}


@router.get("/patient/{patient_id}/glucose-trend")
def get_glucose_trend(patient_id: int, days: int = 30, db: Session = Depends(get_db)):
    trend = analytics_service.get_glucose_trend(db, patient_id, days)
    return {"patient_id": patient_id, "days": days, "trend": trend}