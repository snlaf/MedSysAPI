from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Date, Index
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from ..models.base import Base, BaseModel
from ..models.enums import StatusEnum


class Prescription(Base, BaseModel):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    medication_name = Column(String(200), nullable=False)
    quantity = Column(Float, nullable=False)
    dose_unit = Column(String(50), nullable=False)
    frequency = Column(String(100), nullable=False)
    duration_days = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True, index=True)
    instructions = Column(String(500))
    status = Column(SQLEnum(StatusEnum), nullable=False, default=StatusEnum.active, index=True)

    patient = relationship("Patient", back_populates="prescriptions")
    doctor = relationship("Doctor", back_populates="prescriptions")

    __table_args__ = (
        Index('idx_prescriptions_patient_date', 'patient_id', 'start_date'),
        Index('idx_prescriptions_status', 'status'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Prescription {self.medication_name} for patient {self.patient_id}>"