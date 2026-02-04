from enum import Enum

class GenderEnum(str, Enum):
    male = "м"
    female = "ж"

class StatusEnum(str, Enum):
    active = "активно"
    completed = "завершено"
    cancelled = "отменено"
    pending = "ожидает"

class UserRoleEnum(str, Enum):
    patient = "patient"
    doctor = "doctor"
    admin = "admin"

class MeasurementTypeEnum(str, Enum):
    glucose = "glucose"
    blood_pressure = "blood_pressure"
    pulse = "pulse"
    weight = "weight"
    temperature = "temperature"