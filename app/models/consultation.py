from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Date, Index
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from ..models.base import Base, BaseModel
from ..models.enums import StatusEnum


class ConsultationType(Base):
    __tablename__ = "consultation_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    consultations = relationship("Consultation", back_populates="consultation_type")


class Consultation(Base, BaseModel):
    __tablename__ = "consultations"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    consultation_type_id = Column(Integer, ForeignKey("consultation_types.id"), nullable=False, index=True)
    consultation_date = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Integer)
    notes = Column(String(2000))
    status = Column(SQLEnum(StatusEnum), nullable=False, default=StatusEnum.active, index=True)

    patient = relationship("Patient", foreign_keys=[patient_id], back_populates="consultations_as_patient")
    doctor = relationship("Doctor", foreign_keys=[doctor_id], back_populates="consultations_as_doctor")
    consultation_type = relationship("ConsultationType", back_populates="consultations")

    __table_args__ = (
        Index('idx_consultations_patient_date', 'patient_id', 'consultation_date'),
        Index('idx_consultations_doctor_date', 'doctor_id', 'consultation_date'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Consultation {self.id} patient={self.patient_id} doctor={self.doctor_id}>"