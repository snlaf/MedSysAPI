import csv
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models import (
    patient, doctor, diagnosis, SymptomCategory, symptom,
    prescription, complaint, measurement
)
from app.utils.csv_parser import (
    parse_date, parse_float_safe, parse_int_safe,
    normalize_fio, normalize_email, normalize_phone,
    parse_severity
)
from app.config import Config


class ImportService:

    def __init__(self, db_session: Session, config: Config = Config()):
        self.session = db_session
        self.config = config
        self._init_stats()

        self._patient_cache: Dict[str, int] = {}
        self._doctor_cache: Dict[str, int] = {}
        self._symptom_cache: Dict[str, int] = {}
        self._category_cache: Dict[str, int] = {}
        self._diagnosis_cache: Dict[str, int] = {}

    def _init_stats(self):
        self.stats = {
            "patients": {"imported": 0, "skipped": 0, "errors": 0},
            "doctors": {"imported": 0, "skipped": 0, "errors": 0},
            "prescriptions": {"imported": 0, "skipped": 0, "errors": 0},
            "complaints": {"imported": 0, "skipped": 0, "errors": 0},
            "diagnoses": {"imported": 0, "skipped": 0, "errors": 0},
            "symptoms": {"imported": 0, "skipped": 0, "errors": 0},
            "symptom_categories": {"imported": 0, "skipped": 0, "errors": 0},
            "measurements": {"imported": 0, "skipped": 0, "errors": 0}
        }

    def import_all(self) -> Dict[str, Any]:
        try:
            print("\nНачало импорта данных...")

            print("\nИмпорт справочников...")
            self._import_symptom_categories()
            self._import_symptoms()
            self._import_diagnoses()

            print("\nИмпорт основных сущностей...")
            self._import_doctors()
            self._import_patients()

            print("\nИмпорт зависимых сущностей...")
            self._import_complaints()
            self._import_prescriptions()

            self.session.commit()

            print("\n✅ Импорт завершен успешно!")
            return {
                "success": True,
                "stats": self.stats,
                "message": "Все данные успешно импортированы"
            }

        except SQLAlchemyError as e:
            self.session.rollback()
            error_msg = f"Ошибка базы данных: {str(e)}"
            print(f"\n❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "stats": self.stats
            }

        except Exception as e:
            self.session.rollback()
            error_msg = f"Неожиданная ошибка: {str(e)}"
            return {
                "success": False,
                "error": error_msg,
                "stats": self.stats
            }

    def _import_symptom_categories(self):
        filepath = self.config.DATA_DIR / "symptom_categories.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    name = row.get("Name", "").strip()

                    if not name:
                        self.stats["symptom_categories"]["skipped"] += 1
                        continue

                    existing = self.session.query(SymptomCategory).filter_by(name=name).first()
                    if existing:
                        self._category_cache[name] = existing.id
                        self.stats["symptom_categories"]["skipped"] += 1
                        continue

                    category = SymptomCategory(name=name)

                    try:
                        self.session.add(category)
                        self.session.flush()
                        self._category_cache[name] = category.id
                        self.stats["symptom_categories"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["symptom_categories"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте категорий симптомов: {e}")
            self.stats["symptom_categories"]["errors"] += 1

    def _import_symptoms(self):
        filepath = self.config.DATA_DIR / "symptoms.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    name = row.get("Name", "").strip()
                    description = row.get("Description", "").strip()
                    category_name = row.get("CategoryName", "").strip()

                    if not name:
                        self.stats["symptoms"]["skipped"] += 1
                        continue

                    category_id = None
                    if category_name:
                        category_id = self._category_cache.get(category_name)
                        if not category_id:
                            category = self.session.query(SymptomCategory).filter_by(name=category_name).first()
                            if category:
                                category_id = category.id
                                self._category_cache[category_name] = category_id

                    existing = self.session.query(symptom).filter_by(name=name).first()
                    if existing:
                        self._symptom_cache[name] = existing.id
                        self.stats["symptoms"]["skipped"] += 1
                        continue

                    symptom = symptom(
                        name=name,
                        description=description,
                        category_id=category_id
                    )

                    try:
                        self.session.add(symptom)
                        self.session.flush()
                        self._symptom_cache[name] = symptom.id
                        self.stats["symptoms"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["symptoms"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте симптомов: {e}")
            self.stats["symptoms"]["errors"] += 1

    def _import_diagnoses(self):
        filepath = self.config.DATA_DIR / "diagnoses.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=";")

                for row in reader:
                    code = row.get("Код МКБ-10", "").strip()
                    name = row.get("Название диагноза", "").strip()
                    category = row.get("Категория", "").strip()

                    if not code or not name:
                        self.stats["diagnoses"]["skipped"] += 1
                        continue

                    existing = self.session.query(diagnosis).filter_by(code=code).first()
                    if existing:
                        self._diagnosis_cache[code] = existing.id
                        self.stats["diagnoses"]["skipped"] += 1
                        continue

                    diagnosis = diagnosis(
                        code=code,
                        name=name,
                        category=category
                    )

                    try:
                        self.session.add(diagnosis)
                        self.session.flush()
                        self._diagnosis_cache[code] = diagnosis.id
                        self.stats["diagnoses"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["diagnoses"]["errors"] += 1

        except Exception as e:
            print(f"Ошибка при импорте диагнозов: {e}")
            self.stats["diagnoses"]["errors"] += 1

    def _import_patients(self):
        filepath = self.config.DATA_DIR / "patient.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    if not any(row.values()):
                        continue

                    last_name, first_name, middle_name = normalize_fio([
                        row.get("ФИО", ""),
                        row.get("ФИО.1", ""),
                        row.get("ФИО.2", "")
                    ])

                    if not last_name or not first_name:
                        self.stats["patients"]["skipped"] += 1
                        continue

                    gender_raw = row.get("Пол", "").strip().lower()
                    gender = "м" if gender_raw in ["м", "мужской", "муж"] else "ж"

                    birth_date = parse_date(row.get("Дата рождения", ""))
                    if not birth_date:
                        self.stats["patients"]["skipped"] += 1
                        continue

                    height = parse_float_safe(row.get("Рост (см)") or "")
                    weight = parse_float_safe(row.get("Вес (кг)") or "")

                    if height:
                        if not (self.config.MEDICAL_VALIDATION["height_min"] <= height <=
                                self.config.MEDICAL_VALIDATION["height_max"]):
                            self.stats["patients"]["skipped"] += 1
                            continue

                    if weight:
                        if not (self.config.MEDICAL_VALIDATION["weight_min"] <= weight <=
                                self.config.MEDICAL_VALIDATION["weight_max"]):
                            self.stats["patients"]["skipped"] += 1
                            continue

                    email = normalize_email(row.get("Почта", ""))
                    phone = normalize_phone(row.get("Номер Телефона", ""))

                    patient = patient(
                        last_name=last_name,
                        first_name=first_name,
                        middle_name=middle_name,
                        gender=gender,
                        birth_date=birth_date,
                        city=row.get("Город", "").strip(),
                        street=row.get("Улица", "").strip(),
                        building=row.get("Строение", "").strip(),
                        email=email,
                        phone=phone,
                        height=height,
                        weight=weight
                    )

                    try:
                        self.session.add(patient)
                        self.session.flush()

                        fio_key = f"{last_name} {first_name} {middle_name}".strip()
                        self._patient_cache[fio_key] = patient.id

                        self.stats["patients"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["patients"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте пациентов: {e}")
            self.stats["patients"]["errors"] += 1

    def _import_doctors(self):
        filepath = self.config.DATA_DIR / "doctors.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    last_name, first_name, middle_name = normalize_fio([
                        row.get("ФИО", ""),
                        row.get("ФИО.1", ""),
                        row.get("ФИО.2", "")
                    ])

                    if not last_name or not first_name:
                        self.stats["doctors"]["skipped"] += 1
                        continue

                    email = normalize_email(row.get("Email", ""))
                    phone = normalize_phone(row.get("НомерТелефона", ""))

                    doctor = doctor(
                        last_name=last_name,
                        first_name=first_name,
                        middle_name=middle_name,
                        specialty=row.get("Специальность", "").strip(),
                        department=row.get("Отделение", "").strip(),
                        email=email,
                        phone=phone
                    )

                    try:
                        self.session.add(doctor)
                        self.session.flush()

                        fio_key = f"{last_name} {first_name} {middle_name}".strip()
                        self._doctor_cache[fio_key] = doctor.id

                        self.stats["doctors"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["doctors"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте врачей: {e}")
            self.stats["doctors"]["errors"] += 1

    def _import_complaints(self):
        filepath = self.config.DATA_DIR / "patient_complaints.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    patient_fio = f"{row.get('Patient_FIO', '').strip()} " \
                                  f"{row.get('Patient_FIO.1', '').strip()} " \
                                  f"{row.get('Patient_FIO.2', '').strip()}".strip()

                    patient_id = self._patient_cache.get(patient_fio)
                    if not patient_id:
                        parts = normalize_fio([
                            row.get('Patient_FIO', ''),
                            row.get('Patient_FIO.1', ''),
                            row.get('Patient_FIO.2', '')
                        ])
                        patient = self.session.query(patient).filter_by(
                            last_name=parts[0],
                            first_name=parts[1],
                            middle_name=parts[2]
                        ).first()

                        if not patient:
                            self.stats["complaints"]["skipped"] += 1
                            continue

                        patient_id = patient.id

                    symptom_name = row.get("Symptom_Name", "").strip()
                    symptom_id = self._symptom_cache.get(symptom_name)
                    if not symptom_id:
                        symptom = self.session.query(symptom).filter_by(name=symptom_name).first()
                        if not symptom:
                            self.stats["complaints"]["skipped"] += 1
                            continue
                        symptom_id = symptom.id

                    complaint_date = parse_date(row.get("ComplaintDate", ""))
                    severity = parse_severity(row.get("Severity", ""))
                    description = row.get("Description", "").strip()

                    complaint = complaint(
                        patient_id=patient_id,
                        symptom_id=symptom_id,
                        complaint_date=complaint_date,
                        severity=severity,
                        description=description
                    )

                    try:
                        self.session.add(complaint)
                        self.stats["complaints"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["complaints"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте жалоб: {e}")
            self.stats["complaints"]["errors"] += 1

    def _import_prescriptions(self):
        filepath = self.config.DATA_DIR / "prescriptions.csv"

        if not filepath.exists():
            print(f"Файл не найден: {filepath}")
            return

        try:
            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter=",")

                for row in reader:
                    patient_fio = f"{row.get('Patient_FIO', '').strip()} " \
                                  f"{row.get('Patient_FIO.1', '').strip()} " \
                                  f"{row.get('Patient_FIO.2', '').strip()}".strip()

                    patient_id = self._patient_cache.get(patient_fio)
                    if not patient_id:
                        parts = normalize_fio([
                            row.get('Patient_FIO', ''),
                            row.get('Patient_FIO.1', ''),
                            row.get('Patient_FIO.2', '')
                        ])
                        patient = self.session.query(patient).filter_by(
                            last_name=parts[0],
                            first_name=parts[1],
                            middle_name=parts[2]
                        ).first()

                        if not patient:
                            self.stats["prescriptions"]["skipped"] += 1
                            continue

                        patient_id = patient.id

                    doctor_id = None
                    doctor_fio = f"{row.get('Doctor_FIO', '').strip()} " \
                                 f"{row.get('Doctor_FIO.1', '').strip()} " \
                                 f"{row.get('Doctor_FIO.2', '').strip()}".strip()

                    if doctor_fio.strip():
                        doctor_id = self._doctor_cache.get(doctor_fio)
                        if not doctor_id:
                            parts = normalize_fio([
                                row.get('Doctor_FIO', ''),
                                row.get('Doctor_FIO.1', ''),
                                row.get('Doctor_FIO.2', '')
                            ])
                            doctor = self.session.query(doctor).filter_by(
                                last_name=parts[0],
                                first_name=parts[1],
                                middle_name=parts[2]
                            ).first()

                            if doctor:
                                doctor_id = doctor.id

                    medication_name = row.get("Medication_Name", "").strip()
                    quantity = parse_float_safe(row.get("Quantity"))
                    dose_unit = row.get("Dose_Unit", "").strip()
                    frequency = row.get("Frequency", "").strip()
                    duration_days = parse_int_safe(row.get("DurationInDays"))
                    start_date = parse_date(row.get("StartDate"))
                    end_date = parse_date(row.get("EndDate"))
                    instructions = row.get("Instructions", "").strip()
                    status = row.get("Status", "активно").strip()
                    created_at = parse_date(row.get("CreatedAt"))

                    if not medication_name or not start_date:
                        self.stats["prescriptions"]["skipped"] += 1
                        continue

                    prescription = prescription(
                        patient_id=patient_id,
                        doctor_id=doctor_id,
                        medication_name=medication_name,
                        quantity=quantity,
                        dose_unit=dose_unit,
                        frequency=frequency,
                        duration_days=duration_days,
                        start_date=start_date,
                        end_date=end_date,
                        instructions=instructions,
                        status=status,
                        created_at=created_at if created_at else datetime.utcnow()
                    )

                    try:
                        self.session.add(prescription)
                        self.stats["prescriptions"]["imported"] += 1

                    except IntegrityError:
                        self.session.rollback()
                        self.stats["prescriptions"]["errors"] += 1

        except Exception as e:
            print(f"❌ Ошибка при импорте назначений: {e}")
            self.stats["prescriptions"]["errors"] += 1

    def get_import_summary(self) -> str:
        summary = "\n" + "=" * 70 + "\n"
        summary += "ИТОГОВАЯ СТАТИСТИКА ИМПОРТА ДАННЫХ\n"
        summary += "=" * 70 + "\n\n"

        total_imported = 0
        total_skipped = 0
        total_errors = 0

        for entity, stats in self.stats.items():
            imported = stats["imported"]
            skipped = stats["skipped"]
            errors = stats["errors"]

            total_imported += imported
            total_skipped += skipped
            total_errors += errors

            summary += f"{entity.capitalize():25s} | "
            summary += f"Импортировано: {imported:4d} | "
            summary += f"Пропущено: {skipped:4d} | "
            summary += f"Ошибки: {errors:4d}\n"

        summary += "\n" + "-" * 70 + "\n"
        summary += f"{'ИТОГО':25s} | "
        summary += f"Импортировано: {total_imported:4d} | "
        summary += f"Пропущено: {total_skipped:4d} | "
        summary += f"Ошибки: {total_errors:4d}\n"
        summary += "=" * 70 + "\n"

        return summary

    def print_summary(self):
        print(self.get_import_summary())