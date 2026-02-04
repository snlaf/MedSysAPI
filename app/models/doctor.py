from sqlalchemy import Column, String, Integer, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from ..models.base import Base, BaseModel
from ..models.enums import GenderEnum


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    doctors = relationship("Doctor", back_populates="department")


class Specialization(Base):
    __tablename__ = "specializations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    doctors = relationship("Doctor", back_populates="specialization")


class Doctor(Base, BaseModel):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    surname = Column(String(50), nullable=False, index=True)
    name = Column(String(50), nullable=False, index=True)
    patronim = Column(String(50))
    gender = Column(SQLEnum(GenderEnum), nullable=False)
    specialization_id = Column(Integer, ForeignKey("specializations.id"), nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    doctor_id_code = Column(String(20), unique=True, nullable=False, index=True)

    specialization = relationship("Specialization", back_populates="doctors")
    department = relationship("Department", back_populates="doctors")
    prescriptions = relationship("Prescription", back_populates="doctor", cascade="all, delete-orphan")
    consultations_as_doctor = relationship("Consultation", foreign_keys="[Consultation.doctor_id]",
                                           back_populates="doctor", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_doctors_full_name', 'surname', 'name', 'patronim'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Doctor {self.surname} {self.name} {self.patronim}>"