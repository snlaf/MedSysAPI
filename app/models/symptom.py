from sqlalchemy import Column, String, Integer, ForeignKey, Index
from sqlalchemy.orm import relationship
from ..models.base import Base


class SymptomCategory(Base):
    __tablename__ = "symptom_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)

    symptoms = relationship("Symptom", back_populates="category")


class Symptom(Base):
    __tablename__ = "symptoms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    category_id = Column(Integer, ForeignKey("symptom_categories.id"), nullable=False, index=True)

    category = relationship("SymptomCategory", back_populates="symptoms")
    complaints = relationship("ComplaintSymptom", back_populates="symptom")

    __table_args__ = (
        {'sqlite_autoincrement': True},
    )

    def __repr__(self):
        return f"<Symptom {self.name}>"