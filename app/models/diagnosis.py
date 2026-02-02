from sqlalchemy import Column, String, Index
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Diagnosis(BaseModel, Base):
    __tablename__ = "diagnoses"

    code = Column(String(10), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False, index=True)

    __table_args__ = (
        Index('idx_diagnoses_category', 'category'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<Diagnosis {self.code} - {self.name}>"