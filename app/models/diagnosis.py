from sqlalchemy import Column, String, Integer, ForeignKey, Index
from sqlalchemy.orm import relationship
from .base import Base


class DiagnosisCategory(Base):
    __tablename__ = "diagnosis_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    diagnoses = relationship("Diagnosis", back_populates="category")


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    mkb10_code = Column(String(10), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("diagnosis_categories.id"), nullable=False, index=True)

    category = relationship("DiagnosisCategory", back_populates="diagnoses")

    __table_args__ = (
        {'sqlite_autoincrement': True},
    )

    def __repr__(self):
        return f"<Diagnosis {self.mkb10_code} - {self.name}>"