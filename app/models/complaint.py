from sqlalchemy import Column, String, Date, ForeignKey, Text, Index, Integer
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Complaint(BaseModel, Base):
    __tablename__ = "complaints"

    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    symptom_id = Column(Integer, ForeignKey("symptoms.id", ondelete="SET NULL"), nullable=True, index=True)

    complaint_date = Column(Date, nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)
    description = Column(Text)

    patient = relationship("Patient", back_populates="complaints")
    symptom = relationship("Symptom", back_populates="complaints")

    __table_args__ = (
        Index('idx_complaints_patient_date', 'patient_id', 'complaint_date'),
        Index('idx_complaints_severity', 'severity'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Complaint {self.severity} {self.symptom_id} for patient {self.patient_id}>"