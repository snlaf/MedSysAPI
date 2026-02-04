from sqlalchemy import Column, Float, Integer, ForeignKey, DateTime, Index, String
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import Base, BaseModel
from .enums import MeasurementTypeEnum


class Measurement(Base, BaseModel):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    measurement_type = Column(SQLEnum(MeasurementTypeEnum), nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String(20))
    recorded_at = Column(DateTime, nullable=False, index=True)

    patient = relationship("Patient", back_populates="measurements")

    __table_args__ = (
        Index('idx_measurements_patient_date', 'patient_id', 'recorded_at'),
        Index('idx_measurements_type', 'measurement_type'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Measurement {self.measurement_type}={self.value} {self.unit}>"