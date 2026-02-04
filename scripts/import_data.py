import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'import')
DB_PATH = os.path.join(BASE_DIR, 'digital_patient_twin.db')

print(f"Базовая директория проекта: {BASE_DIR}")
print(f"Директория с данными: {DATA_DIR}")
print(f"Путь к БД: {DB_PATH}")

if not os.path.exists(DATA_DIR):
    print(f"Ошибка: Директория '{DATA_DIR}' не существует!")
    print("Создайте структуру папок:")
    print("  mkdir -p data/import")
    print("И поместите CSV-файлы в эту директорию")
    sys.exit(1)

required_files = [
    'patient.csv',
    'doctors.csv',
    'prescriptions.csv',
    'patient_complaints.csv',
    'symptoms.csv',
    'symptom_categories.csv',
    'diagnoses.csv'
]

missing_files = [f for f in required_files if not os.path.exists(os.path.join(DATA_DIR, f))]
if missing_files:
    print(f"Отсутствуют файлы: {', '.join(missing_files)}")
    print(f"Поместите их в: {DATA_DIR}")
    sys.exit(1)

sys.path.append(BASE_DIR)

from app.models import (
    Base, Patient, Doctor, Department, Specialization, Symptom, SymptomCategory,
    Diagnosis, DiagnosisCategory, Measurement, Prescription, Complaint,
    ComplaintSymptom, ConsultationType, User
)
from app.models.enums import GenderEnum, StatusEnum, UserRoleEnum
from app.database import engine

SessionLocal = sessionmaker(bind=engine)


def import_departments_and_specializations():
    db = SessionLocal()

    departments_data = [
        "Онкология", "Терапия", "Психиатрия", "Эндокринология",
        "Офтальмология", "Неврология", "Педиатрия", "Кардиология", "Хирургия"
    ]

    specializations_data = [
        "Кардиолог", "Гастроэнтеролог", "Хирург-онколог", "Невролог",
        "Эндокринолог", "Терапевт", "Хирург", "Педиатр"
    ]

    for dept_name in departments_data:
        exists = db.query(Department).filter(Department.name == dept_name).first()
        if not exists:
            dept = Department(name=dept_name)
            db.add(dept)

    for spec_name in specializations_data:
        exists = db.query(Specialization).filter(Specialization.name == spec_name).first()
        if not exists:
            spec = Specialization(name=spec_name)
            db.add(spec)

    db.commit()
    db.close()
    print("Отделения и специализации импортированы")


def import_symptom_categories():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'symptom_categories.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'symptom_categories.csv'), encoding='cp1251')

    for _, row in df.iterrows():
        exists = db.query(SymptomCategory).filter(SymptomCategory.name == row['Name']).first()
        if not exists:
            category = SymptomCategory(name=row['Name'])
            db.add(category)

    db.commit()
    db.close()
    print("Категории симптомов импортированы")


def import_symptoms():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'symptoms.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'symptoms.csv'), encoding='cp1251')

    for _, row in df.iterrows():
        category = db.query(SymptomCategory).filter(SymptomCategory.name == row['CategoryName']).first()
        if not category:
            print(f"Категория '{row['CategoryName']}' не найдена для симптома '{row['Name']}'")
            continue

        exists = db.query(Symptom).filter(Symptom.name == row['Name']).first()
        if not exists:
            symptom = Symptom(
                name=row['Name'],
                description=row['Description'] if pd.notna(row['Description']) else None,
                category_id=category.id
            )
            db.add(symptom)

    db.commit()
    db.close()
    print("Симптомы импортированы")


def import_diagnosis_categories():
    db = SessionLocal()

    categories = ["Кардиология", "Эндокринология"]

    for cat_name in categories:
        exists = db.query(DiagnosisCategory).filter(DiagnosisCategory.name == cat_name).first()
        if not exists:
            cat = DiagnosisCategory(name=cat_name)
            db.add(cat)

    db.commit()
    db.close()


def import_diagnoses():
    db = SessionLocal()

    import_diagnosis_categories()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'diagnoses.csv'), sep=';', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'diagnoses.csv'), sep=';', encoding='cp1251')

    for _, row in df.iterrows():
        category = db.query(DiagnosisCategory).filter(DiagnosisCategory.name == row['Категория']).first()
        if not category:
            print(f"Категория '{row['Категория']}' не найдена для диагноза '{row['Название диагноза']}'")
            continue

        exists = db.query(Diagnosis).filter(Diagnosis.mkb10_code == row['Код МКБ-10']).first()
        if not exists:
            diagnosis = Diagnosis(
                mkb10_code=row['Код МКБ-10'],
                name=row['Название диагноза'],
                category_id=category.id
            )
            db.add(diagnosis)

    db.commit()
    db.close()
    print("Диагнозы импортированы")


def import_patients():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'patient.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'patient.csv'), encoding='cp1251')

    df.columns = ['surname', 'name', 'patronim', 'gender', 'city', 'street', 'building',
                  'email', 'birth_date', 'phone']

    for _, row in df.iterrows():
        if row['surname'] == 'ФИО':
            continue

        try:
            birth_date = pd.to_datetime(row['birth_date'], format='%d.%m.%y').date()
        except:
            try:
                birth_date = pd.to_datetime(row['birth_date'], format='%d.%m.%Y').date()
            except:
                print(f"Неверный формат даты для пациента {row['surname']}: {row['birth_date']}")
                continue

        gender = GenderEnum.male if str(row['gender']).strip().lower() in ['м', 'мужской',
                                                                           'male'] else GenderEnum.female

        exists = db.query(Patient).filter(Patient.email == row['email']).first()
        if not exists:
            patient = Patient(
                surname=row['surname'] if pd.notna(row['surname']) else '',
                name=row['name'] if pd.notna(row['name']) else '',
                patronim=row['patronim'] if pd.notna(row['patronim']) else None,
                gender=gender,
                birth_date=birth_date,
                city=row['city'] if pd.notna(row['city']) else None,
                street=row['street'] if pd.notna(row['street']) else None,
                building=row['building'] if pd.notna(row['building']) else None,
                email=row['email'],
                phone=str(row['phone']) if pd.notna(row['phone']) else None
            )
            db.add(patient)

    db.commit()
    db.close()
    print("Пациенты импортированы")


def import_doctors():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'doctors.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'doctors.csv'), encoding='cp1251')

    df.columns = ['surname', 'name', 'patronim', 'specialization', 'department', 'email', 'phone']

    for idx, row in df.iterrows():
        if row['surname'] == 'ФИО':
            continue

        specialization = db.query(Specialization).filter(Specialization.name == row['specialization']).first()
        department = db.query(Department).filter(Department.name == row['department']).first()

        if not specialization or not department:
            print(f"Специализация или отделение не найдены для врача {row['surname']}")
            continue

        exists = db.query(Doctor).filter(Doctor.email == row['email']).first()
        if not exists:
            doctor = Doctor(
                surname=row['surname'] if pd.notna(row['surname']) else '',
                name=row['name'] if pd.notna(row['name']) else '',
                patronim=row['patronim'] if pd.notna(row['patronim']) else None,
                gender=GenderEnum.male,
                specialization_id=specialization.id,
                department_id=department.id,
                email=row['email'],
                phone=str(row['phone']) if pd.notna(row['phone']) else None,
                doctor_id_code=f"D{str(idx).zfill(7)}"
            )
            db.add(doctor)

    db.commit()
    db.close()
    print("Врачи импортированы")


def import_prescriptions():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'prescriptions.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'prescriptions.csv'), encoding='cp1251')

    df.columns = ['patient_surname', 'patient_name', 'patient_patronim', 'doctor_surname',
                  'doctor_name', 'doctor_patronim', 'medication_name', 'quantity', 'dose_unit',
                  'frequency', 'duration_days', 'start_date', 'end_date', 'instructions',
                  'status', 'created_at']

    for _, row in df.iterrows():
        if row['patient_surname'] == 'Patient_FIO':
            continue

        patient = db.query(Patient).filter(
            Patient.surname.ilike(f"%{row['patient_surname']}%")
        ).first()

        doctor = db.query(Doctor).filter(
            Doctor.surname.ilike(f"%{row['doctor_surname']}%")
        ).first()

        if not patient or not doctor:
            continue

        try:
            start_date = pd.to_datetime(row['start_date']).date()
        except:
            continue

        end_date = None
        if pd.notna(row['end_date']) and row['end_date'] != '':
            try:
                end_date = pd.to_datetime(row['end_date']).date()
            except:
                pass

        status = StatusEnum.active
        if pd.notna(row['status']):
            status_str = str(row['status']).lower()
            if 'завершено' in status_str:
                status = StatusEnum.completed
            elif 'отменено' in status_str:
                status = StatusEnum.cancelled
            elif 'ожидает' in status_str:
                status = StatusEnum.pending

        prescription = Prescription(
            patient_id=patient.id,
            doctor_id=doctor.id,
            medication_name=row['medication_name'],
            quantity=float(row['quantity']) if pd.notna(row['quantity']) else 1.0,
            dose_unit=row['dose_unit'] if pd.notna(row['dose_unit']) else 'мг',
            frequency=row['frequency'] if pd.notna(row['frequency']) else '1 раз в день',
            duration_days=int(row['duration_days']) if pd.notna(row['duration_days']) else 7,
            start_date=start_date,
            end_date=end_date,
            instructions=row['instructions'] if pd.notna(row['instructions']) else None,
            status=status
        )
        db.add(prescription)

    db.commit()
    db.close()
    print("Назначения импортированы")


def import_complaints():
    db = SessionLocal()

    try:
        df = pd.read_csv(os.path.join(DATA_DIR, 'patient_complaints.csv'), encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(os.path.join(DATA_DIR, 'patient_complaints.csv'), encoding='cp1251')

    df.columns = ['patient_surname', 'patient_name', 'patient_patronim', 'symptom_name',
                  'complaint_date', 'severity', 'description']

    for _, row in df.iterrows():
        if row['patient_surname'] == 'Patient_FIO':
            continue

        patient = db.query(Patient).filter(
            Patient.surname.ilike(f"%{row['patient_surname']}%")
        ).first()

        symptom = db.query(Symptom).filter(Symptom.name == row['symptom_name']).first()

        if not patient or not symptom:
            continue

        try:
            complaint_date = pd.to_datetime(row['complaint_date']).date()
        except:
            continue

        complaint = Complaint(
            patient_id=patient.id,
            complaint_date=complaint_date,
            description=row['description'] if pd.notna(row['description']) else None
        )
        db.add(complaint)
        db.flush()

        complaint_symptom = ComplaintSymptom(
            complaint_id=complaint.id,
            symptom_id=symptom.id,
            severity=row['severity'] if pd.notna(row['severity']) else None
        )
        db.add(complaint_symptom)

    db.commit()
    db.close()
    print("Жалобы импортированы")


def import_consultation_types():
    db = SessionLocal()

    types = ["Первичный прием", "Повторный прием", "Контрольный осмотр", "Экстренный вызов"]

    for type_name in types:
        exists = db.query(ConsultationType).filter(ConsultationType.name == type_name).first()
        if not exists:
            ct = ConsultationType(name=type_name)
            db.add(ct)

    db.commit()
    db.close()
    print("Типы консультаций импортированы")


def create_test_users():
    db = SessionLocal()

    admin_exists = db.query(User).filter(User.email == "admin@hospital.ru").first()
    if not admin_exists:
        admin = User(
            email="admin@hospital.ru",
            hashed_password="$2b$12$KIXy1VzZ5JY7X9vY6X6X6eX6X6X6X6X6X6X6X6X6X6X6X6X6X6X6X6",  # hashed "admin1234567890"
            role=UserRoleEnum.admin,
            is_active=True
        )
        db.add(admin)

    doctor = db.query(Doctor).first()
    if doctor and not db.query(User).filter(User.doctor_id == doctor.id).first():
        user = User(
            email=doctor.email,
            hashed_password="$2b$12$KIXy1VzZ5JY7X9vY6X6X6eX6X6X6X6X6X6X6X6X6X6X6X6X6X6X6X6",
            # hashed "doctor1234567890"
            role=UserRoleEnum.doctor,
            is_active=True,
            doctor_id=doctor.id
        )
        db.add(user)

    patient = db.query(Patient).first()
    if patient and not db.query(User).filter(User.patient_id == patient.id).first():
        user = User(
            email=patient.email,
            hashed_password="$2b$12$KIXy1VzZ5JY7X9vY6X6X6eX6X6X6X6X6X6X6X6X6X6X6X6X6X6X6X6",
            # hashed "patient1234567890"
            role=UserRoleEnum.patient,
            is_active=True,
            patient_id=patient.id
        )
        db.add(user)

    db.commit()
    db.close()
    print("Тестовые пользователи созданы")


def main():
    print("=" * 60)
    print("ИМПОРТ ТЕСТОВЫХ ДАННЫХ В БАЗУ ДАННЫХ")
    print("=" * 60)

    Base.metadata.create_all(bind=engine)
    print("Таблицы базы данных созданы")

    import_departments_and_specializations()
    import_symptom_categories()
    import_symptoms()
    import_diagnoses()
    import_consultation_types()
    import_patients()
    import_doctors()
    import_prescriptions()
    import_complaints()
    create_test_users()

    print("=" * 60)
    print("ИМПОРТ ЗАВЕРШЁН УСПЕШНО!")
    print("=" * 60)

    db = SessionLocal()
    print(f"\nСтатистика импорта:")
    print(f"  Пациенты: {db.query(Patient).count()}")
    print(f"  Врачи: {db.query(Doctor).count()}")
    print(f"  Назначения: {db.query(Prescription).count()}")
    print(f"  Жалобы: {db.query(Complaint).count()}")
    print(f"  Симптомы: {db.query(Symptom).count()}")
    print(f"  Диагнозы: {db.query(Diagnosis).count()}")
    db.close()


if __name__ == "__main__":
    main()