import os
from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data" / "import"
    DB_PATH = BASE_DIR / "data" / "database" / "medical_digital_twin.db"

    MEDICAL_VALIDATION = {
        "height_min": 100,
        "height_max": 250,
        "weight_min": 30,
        "weight_max": 300,
        "bp_systolic_min": 60,
        "bp_systolic_max": 250,
        "bp_diastolic_min": 40,
        "bp_diastolic_max": 150,
        "glucose_min": 2.0,
        "glucose_max": 20.0,
        "pulse_min": 40,
        "pulse_max": 180
    }

    DATE_FORMATS = ["%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d"]