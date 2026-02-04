from sqlalchemy import Column, String, Integer, ForeignKey, Boolean, Index
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from ..models.base import Base, BaseModel
from ..models.enums import UserRoleEnum


class User(Base, BaseModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(200), nullable=False)
    role = Column(SQLEnum(UserRoleEnum), nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True, unique=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=True, unique=True)

    patient = relationship("Patient", backref="user_account")
    doctor = relationship("Doctor", backref="user_account")

    __table_args__ = (
        Index('idx_users_role', 'role'),
        {'sqlite_autoincrement': True}
    )

    def __repr__(self):
        return f"<User {self.email} role={self.role}>"