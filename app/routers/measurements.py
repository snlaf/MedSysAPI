from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from ..database import get_db
from ..models import Measurement, Patient
from ..schemas import measurement as measurement_schemas
from ..models.enums import MeasurementTypeEnum

router = APIRouter(prefix="/measurements", tags=["Measurements"])


@router.post("/", response_model=measurement_schemas.MeasurementResponse, status_code=status.HTTP_201_CREATED)
def create_measurement(measurement: measurement_schemas.MeasurementCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == measurement.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db_measurement = Measurement(**measurement.model_dump())
    db.add(db_measurement)
    db.commit()
    db.refresh(db_measurement)
    return db_measurement


@router.get("/", response_model=List[measurement_schemas.MeasurementResponse])
def get_measurements(
        patient_id: int = None,
        measurement_type: MeasurementTypeEnum = None,
        start_date: datetime = None,
        end_date: datetime = None,
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    query = db.query(Measurement)

    if patient_id:
        query = query.filter(Measurement.patient_id == patient_id)

    if measurement_type:
        query = query.filter(Measurement.measurement_type == measurement_type)

    if start_date:
        query = query.filter(Measurement.recorded_at >= start_date)

    if end_date:
        query = query.filter(Measurement.recorded_at <= end_date)

    measurements = query.order_by(Measurement.recorded_at.desc()).offset(skip).limit(limit).all()
    return measurements


@router.get("/{measurement_id}", response_model=measurement_schemas.MeasurementResponse)
def get_measurement(measurement_id: int, db: Session = Depends(get_db)):
    measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if not measurement:
        raise HTTPException(status_code=404, detail="Measurement not found")
    return measurement


@router.put("/{measurement_id}", response_model=measurement_schemas.MeasurementResponse)
def update_measurement(measurement_id: int, measurement_update: measurement_schemas.MeasurementUpdate,
                       db: Session = Depends(get_db)):
    db_measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if not db_measurement:
        raise HTTPException(status_code=404, detail="Measurement not found")

    update_data = measurement_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_measurement, key, value)

    db.commit()
    db.refresh(db_measurement)
    return db_measurement


@router.delete("/{measurement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_measurement(measurement_id: int, db: Session = Depends(get_db)):
    db_measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if not db_measurement:
        raise HTTPException(status_code=404, detail="Measurement not found")

    db.delete(db_measurement)
    db.commit()
    return None


@router.get("/patient/{patient_id}/latest")
def get_latest_measurements(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    latest_glucose = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == MeasurementTypeEnum.glucose
    ).order_by(Measurement.recorded_at.desc()).first()

    latest_bp = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == MeasurementTypeEnum.blood_pressure
    ).order_by(Measurement.recorded_at.desc()).first()

    latest_pulse = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == MeasurementTypeEnum.pulse
    ).order_by(Measurement.recorded_at.desc()).first()

    latest_weight = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == MeasurementTypeEnum.weight
    ).order_by(Measurement.recorded_at.desc()).first()

    latest_temperature = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == MeasurementTypeEnum.temperature
    ).order_by(Measurement.recorded_at.desc()).first()

    return {
        "patient_id": patient_id,
        "glucose": {
            "value": latest_glucose.value if latest_glucose else None,
            "unit": latest_glucose.unit if latest_glucose else None,
            "recorded_at": latest_glucose.recorded_at.isoformat() if latest_glucose else None
        },
        "blood_pressure": {
            "value": latest_bp.value if latest_bp else None,
            "unit": latest_bp.unit if latest_bp else None,
            "recorded_at": latest_bp.recorded_at.isoformat() if latest_bp else None
        },
        "pulse": {
            "value": latest_pulse.value if latest_pulse else None,
            "unit": latest_pulse.unit if latest_pulse else None,
            "recorded_at": latest_pulse.recorded_at.isoformat() if latest_pulse else None
        },
        "weight": {
            "value": latest_weight.value if latest_weight else None,
            "unit": latest_weight.unit if latest_weight else None,
            "recorded_at": latest_weight.recorded_at.isoformat() if latest_weight else None
        },
        "temperature": {
            "value": latest_temperature.value if latest_temperature else None,
            "unit": latest_temperature.unit if latest_temperature else None,
            "recorded_at": latest_temperature.recorded_at.isoformat() if latest_temperature else None
        }
    }


@router.get("/patient/{patient_id}/history/{measurement_type}")
def get_measurement_history(
        patient_id: int,
        measurement_type: MeasurementTypeEnum,
        days: int = 30,
        db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    measurements = db.query(Measurement).filter(
        Measurement.patient_id == patient_id,
        Measurement.measurement_type == measurement_type,
        Measurement.recorded_at >= start_date,
        Measurement.recorded_at <= end_date
    ).order_by(Measurement.recorded_at).all()

    if not measurements:
        return {
            "patient_id": patient_id,
            "measurement_type": measurement_type,
            "days": days,
            "count": 0,
            "values": [],
            "average": None,
            "min": None,
            "max": None
        }

    values = [m.value for m in measurements]
    timestamps = [m.recorded_at.isoformat() for m in measurements]

    return {
        "patient_id": patient_id,
        "measurement_type": measurement_type,
        "days": days,
        "count": len(values),
        "values": values,
        "timestamps": timestamps,
        "average": round(sum(values) / len(values), 2),
        "min": min(values),
        "max": max(values),
        "unit": measurements[0].unit if measurements[0].unit else None
    }


@router.get("/patient/{patient_id}/statistics")
def get_patient_measurements_statistics(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    total_measurements = db.query(Measurement).filter(Measurement.patient_id == patient_id).count()

    stats = {}
    for m_type in MeasurementTypeEnum:
        count = db.query(Measurement).filter(
            Measurement.patient_id == patient_id,
            Measurement.measurement_type == m_type
        ).count()

        latest = db.query(Measurement).filter(
            Measurement.patient_id == patient_id,
            Measurement.measurement_type == m_type
        ).order_by(Measurement.recorded_at.desc()).first()

        stats[m_type.value] = {
            "count": count,
            "latest_value": latest.value if latest else None,
            "latest_unit": latest.unit if latest else None,
            "latest_recorded_at": latest.recorded_at.isoformat() if latest else None
        }

    return {
        "patient_id": patient_id,
        "total_measurements": total_measurements,
        "measurements_by_type": stats
    }