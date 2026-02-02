import sqlite3
from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.engine import Engine
from typing import Optional
from contextlib import contextmanager

from app.config import Config
from app.models import base


class DatabaseService:

    def __init__(self, db_path: Optional[Path] = None, config: Config = Config()):
        self.config = config
        self.db_path = db_path or config.DB_PATH

        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            echo=False,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True
        )

        @event.listens_for(Engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA temp_store=MEMORY")
            cursor.execute("PRAGMA cache_size=-64000")
            cursor.close()

        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False
        )
        self.scoped_session = scoped_session(self.session_factory)

    def get_session(self):
        return self.scoped_session()

    @contextmanager
    def session_scope(self):
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def create_tables(self):
        base.metadata.create_all(self.engine)

        self._create_optimized_indexes()

        self._initialize_reference_data()

    def _create_optimized_indexes(self):
        with self.engine.connect() as conn:
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_measurements_patient_date
                             ON measurements(patient_id, measurement_date DESC)
                         ''')
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_measurements_glucose
                             ON measurements(glucose) WHERE glucose IS NOT NULL
                         ''')
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_measurements_bp
                             ON measurements(systolic_bp, diastolic_bp)
                             WHERE systolic_bp IS NOT NULL AND diastolic_bp IS NOT NULL
                         ''')

            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_prescriptions_patient_status
                             ON prescriptions(patient_id, status, start_date DESC)
                         ''')
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_prescriptions_date_range
                             ON prescriptions(start_date, end_date)
                         ''')

            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_complaints_patient_date
                             ON complaints(patient_id, complaint_date DESC)
                         ''')
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_complaints_symptom_severity
                             ON complaints(symptom_id, severity)
                         ''')

            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_patients_fulltext
                             ON patients(last_name, first_name, middle_name, birth_date)
                         ''')
            conn.execute('''
                         CREATE INDEX IF NOT EXISTS idx_patients_gender_birth
                             ON patients(gender, birth_date)
                         ''')

            conn.commit()

    def _initialize_reference_data(self):
        session = self.get_session()
        try:
            from app.models import SymptomCategory
            if session.query(SymptomCategory).count() == 0:
                default_categories = [
                    "Сердечно-сосудистые",
                    "Неврологические",
                    "Дыхательные",
                    "Желудочно-кишечные",
                    "Эндокринные",
                    "Иммунные",
                    "Кожные",
                    "Метаболические"
                ]
                for name in default_categories:
                    session.add(SymptomCategory(name=name))
                session.commit()

            from app.models import Diagnosis
            if session.query(Diagnosis).count() == 0:
                default_diagnoses = [
                    ("I10", "Эссенциальная (первичная) гипертензия", "Кардиология"),
                    ("E11", "Сахарный диабет 2 типа", "Эндокринология"),
                    ("I25.1", "Атеросклеротическая болезнь сердца", "Кардиология"),
                    ("I50.9", "Сердечная недостаточность, неуточненная", "Кардиология"),
                    ("E78.5", "Дислипидемия, неуточненная", "Эндокринология"),
                    ("I48", "Фибрилляция предсердий", "Кардиология"),
                    ("E66.9", "Ожирение, неуточненное", "Эндокринология"),
                    ("E03.9", "Гипотиреоз, неуточненный", "Эндокринология"),
                    ("I21.9", "Острый инфаркт миокарда, неуточненный", "Кардиология"),
                    ("E05.9", "Тиреотоксикоз, неуточненный", "Эндокринология")
                ]
                for code, name, category in default_diagnoses:
                    session.add(Diagnosis(code=code, name=name, category=category))
                session.commit()

        except Exception as e:
            session.rollback()
            print(f"Ошибка инициализации справочников: {e}")
        finally:
            session.close()

    def drop_tables(self):
        base.metadata.drop_all(self.engine)

    def get_db_stats(self) -> dict:
        session = self.get_session()
        try:
            from app.models import (
                Patient, Doctor, Diagnosis, SymptomCategory, Symptom,
                Prescription, Complaint, Measurement
            )

            stats = {
                "patients": session.query(Patient).count(),
                "doctors": session.query(Doctor).count(),
                "diagnoses": session.query(Diagnosis).count(),
                "symptom_categories": session.query(SymptomCategory).count(),
                "symptoms": session.query(Symptom).count(),
                "prescriptions": session.query(Prescription).count(),
                "complaints": session.query(Complaint).count(),
                "measurements": session.query(Measurement).count(),
                "db_size_mb": self.db_path.stat().st_size / (1024 * 1024) if self.db_path.exists() else 0
            }
            return stats
        finally:
            session.close()

    def close(self):
        self.engine.dispose()
        self.scoped_session.remove()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()