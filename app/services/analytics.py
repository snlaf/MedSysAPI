from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from ..models import Measurement, Prescription, Patient, Complaint
from ..models.enums import StatusEnum, MeasurementTypeEnum


def get_patient_statistics(db: Session, patient_id: int):
    measurements_count = db.query(Measurement).filter(Measurement.patient_id == patient_id).count()
    active_prescriptions = db.query(Prescription).filter(
        and_(
            Prescription.patient_id == patient_id,
            Prescription.status == StatusEnum.active
        )
    ).count()
    complaints_count = db.query(Complaint).filter(Complaint.patient_id == patient_id).count()

    return {
        "measurements_count": measurements_count,
        "active_prescriptions": active_prescriptions,
        "complaints_count": complaints_count
    }


def get_treatment_adherence(db: Session, patient_id: int):
    total_prescriptions = db.query(Prescription).filter(Prescription.patient_id == patient_id).count()
    completed_prescriptions = db.query(Prescription).filter(
        and_(
            Prescription.patient_id == patient_id,
            Prescription.status == StatusEnum.completed
        )
    ).count()

    if total_prescriptions == 0:
        return 0.0

    adherence_rate = (completed_prescriptions / total_prescriptions) * 100
    return round(adherence_rate, 2)


def get_glucose_trend(db: Session, patient_id: int, days: int = 30):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    measurements = db.query(Measurement).filter(
        and_(
            Measurement.patient_id == patient_id,
            Measurement.measurement_type == MeasurementTypeEnum.glucose,
            Measurement.recorded_at >= start_date,
            Measurement.recorded_at <= end_date
        )
    ).order_by(Measurement.recorded_at).all()

    if not measurements:
        return {"trend": "no_data", "values": []}

    values = [m.value for m in measurements]
    avg_glucose = sum(values) / len(values)

    if len(values) < 2:
        trend = "stable"
    elif values[-1] > values[0] * 1.1:
        trend = "increasing"
    elif values[-1] < values[0] * 0.9:
        trend = "decreasing"
    else:
        trend = "stable"

    return {
        "trend": trend,
        "average": round(avg_glucose, 2),
        "values": values,
        "count": len(values)
    }