from sqlalchemy import Column, String, Integer, ForeignKey, Date, Index
from sqlalchemy.orm import relationship
from ..models.base import Base, BaseModel


class Complaint(Base, BaseModel):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    complaint_date = Column(Date, nullable=False, index=True)
    description = Column(String(1000))

    patient = relationship("Patient", back_populates="complaints")
    symptoms = relationship("ComplaintSymptom", back_populates="complaint", cascade="all, delete-orphan")

    __table_args__ = (
        {'sqlite_autoincrement': True},
    )

    def __repr__(self):
        return f"<Complaint {self.id} by patient {self.patient_id}>"


class ComplaintSymptom(Base):
    __tablename__ = "complaint_symptoms"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaints.id"), nullable=False, index=True)
    symptom_id = Column(Integer, ForeignKey("symptoms.id"), nullable=False, index=True)
    severity = Column(String(50))

    complaint = relationship("Complaint", back_populates="symptoms")
    symptom = relationship("Symptom", back_populates="complaints")

    __table_args__ = (
        Index('idx_complaint_symptoms_unique', 'complaint_id', 'symptom_id', unique=True),
        {'sqlite_autoincrement': True}
    )