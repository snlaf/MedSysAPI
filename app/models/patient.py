from sqlalchemy import Column, String, Date, Float, Integer, Index
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import Base, BaseModel
from .enums import GenderEnum


class Patient(Base, BaseModel):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    surname = Column(String(50), nullable=False, index=True)
    name = Column(String(50), nullable=False, index=True)
    patronim = Column(String(50))
    gender = Column(SQLEnum(GenderEnum), nullable=False)
    birth_date = Column(Date, nullable=False, index=True)
    city = Column(String(100))
    street = Column(String(100))
    building = Column(String(20))
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    height = Column(Float, nullable=True)
    weight = Column(Float, nullable=True)

    complaints = relationship("Complaint", back_populates="patient", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="patient", cascade="all, delete-orphan")
    measurements = relationship("Measurement", back_populates="patient", cascade="all, delete-orphan")
    consultations_as_patient = relationship("Consultation", foreign_keys="[Consultation.patient_id]",
                                            back_populates="patient", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_patients_full_name', 'surname', 'name', 'patronim'),
        Index('idx_patients_birth_date', 'birth_date'),
        Index('idx_patients_city', 'city'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Patient {self.surname} {self.name} {self.patronim}>"