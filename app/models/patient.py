from sqlalchemy import Column, String, Date, Enum, Float, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel
import enum


class GenderEnum(enum.Enum):
    male = "м"
    female = "ж"


class Patient(BaseModel, Base):
    __tablename__ = "patients"

    last_name = Column(String(50), nullable=False, index=True)
    first_name = Column(String(50), nullable=False, index=True)
    middle_name = Column(String(50))
    gender = Column(Enum(GenderEnum), nullable=False)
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

    __table_args__ = (
        Index('idx_patients_full_name', 'last_name', 'first_name', 'middle_name'),
        Index('idx_patients_birth_date', 'birth_date'),
        Index('idx_patients_city', 'city'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Patient {self.last_name} {self.first_name} {self.middle_name}>"