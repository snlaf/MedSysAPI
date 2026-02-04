from fastapi import APIRouter

from .auth import router as auth_router
from .patients import router as patients_router
from .doctors import router as doctors_router
from .measurements import router as measurements_router
from .prescriptions import router as prescriptions_router
from .complaints import router as complaints_router
from .consultations import router as consultations_router
from .analytics import router as analytics_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(patients_router, prefix="/patients", tags=["Patients"])
api_router.include_router(doctors_router, prefix="/doctors", tags=["Doctors"])
api_router.include_router(measurements_router, prefix="/measurements", tags=["Measurements"])
api_router.include_router(prescriptions_router, prefix="/prescriptions", tags=["Prescriptions"])
api_router.include_router(complaints_router, prefix="/complaints", tags=["Complaints"])
api_router.include_router(consultations_router, prefix="/consultations", tags=["Consultations"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])

__all__ = [
    "auth_router",
    "patients_router",
    "doctors_router",
    "measurements_router",
    "prescriptions_router",
    "complaints_router",
    "consultations_router",
    "analytics_router",
    "api_router",
]