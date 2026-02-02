from sqlalchemy import Column, Float, Integer, Date, ForeignKey, String, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Measurement(BaseModel, Base):
    __tablename__ = "measurements"

    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)

    measurement_date = Column(Date, nullable=False, index=True)

    glucose = Column(Float, nullable=True)
    systolic_bp = Column(Integer, nullable=True)
    diastolic_bp = Column(Integer, nullable=True)
    pulse = Column(Integer, nullable=True)
    weight = Column(Float, nullable=True)

    notes = Column(String(500))

    patient = relationship("Patient", back_populates="measurements")

    __table_args__ = (
        Index('idx_measurements_patient_date', 'patient_id', 'measurement_date DESC'),
        Index('idx_measurements_date_only', 'measurement_date'),
        Index('idx_measurements_glucose', 'glucose'),
        Index('idx_measurements_bp', 'systolic_bp', 'diastolic_bp'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Measurement {self.measurement_date} for patient {self.patient_id}>"