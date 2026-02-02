from sqlalchemy import Column, String, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Doctor(BaseModel, Base):
    __tablename__ = "doctors"

    last_name = Column(String(50), nullable=False, index=True)
    first_name = Column(String(50), nullable=False, index=True)
    middle_name = Column(String(50))
    specialty = Column(String(100), nullable=False, index=True)
    department = Column(String(100), index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True)

    prescriptions = relationship("Prescription", back_populates="doctor", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_doctors_full_name', 'last_name', 'first_name', 'middle_name'),
        Index('idx_doctors_specialty_dept', 'specialty', 'department'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Doctor {self.last_name} {self.first_name} ({self.specialty})>"