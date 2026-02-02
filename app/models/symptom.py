from sqlalchemy import Column, String, ForeignKey, Text, Index, Integer
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Symptom(BaseModel, Base):
    __tablename__ = "symptoms"

    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text)
    category_id = Column(Integer, ForeignKey("symptom_categories.id", ondelete="SET NULL"), nullable=True, index=True)

    category = relationship("SymptomCategory", back_populates="symptoms")
    complaints = relationship("Complaint", back_populates="symptom", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_symptoms_category', 'category_id'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Symptom {self.name}>"