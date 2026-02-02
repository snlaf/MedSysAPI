from sqlalchemy import Column, String, Float, Integer, Date, Enum, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel
import enum
from datetime import datetime


class PrescriptionStatusEnum(enum.Enum):
    active = "активно"
    completed = "завершено"
    cancelled = "отменено"


class Prescription(BaseModel, Base):
    __tablename__ = "prescriptions"

    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True, index=True)

    medication_name = Column(String(100), nullable=False)
    quantity = Column(Float, nullable=False)
    dose_unit = Column(String(20), nullable=False)
    frequency = Column(String(50), nullable=False)
    duration_days = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True, index=True)
    instructions = Column(Text)
    status = Column(Enum(PrescriptionStatusEnum), default=PrescriptionStatusEnum.active, nullable=False, index=True)

    patient = relationship("Patient", back_populates="prescriptions")
    doctor = relationship("Doctor", back_populates="prescriptions")

    __table_args__ = (
        Index('idx_prescriptions_patient_date', 'patient_id', 'start_date'),
        Index('idx_prescriptions_status_date', 'status', 'start_date'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Prescription {self.medication_name} for patient {self.patient_id}>"