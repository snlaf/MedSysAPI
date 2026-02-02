from sqlalchemy import Column, String, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class SymptomCategory(BaseModel, Base):
    __tablename__ = "symptom_categories"

    name = Column(String(100), unique=True, nullable=False, index=True)

    symptoms = relationship("Symptom", back_populates="category", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_symptom_categories_name', 'name'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<SymptomCategory {self.name}>"