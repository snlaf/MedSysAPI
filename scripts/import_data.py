import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from app.services.database_services import DatabaseService
from app.services.import_services import ImportService
from app.config import Config


def main():
    print("=" * 70)
    print("🏥 МОДУЛЬ А: СИСТЕМА ХРАНЕНИЯ МЕДИЦИНСКИХ ДАННЫХ")
    print("   Импорт данных в БД 'Цифровой двойник пациента'")
    print("=" * 70)

    data_dir = Config().DATA_DIR
    required_files = [
        "patient.csv",
        "doctors.csv",
        "prescriptions.csv",
        "patient_complaints.csv",
        "diagnoses.csv",
        "symptoms.csv",
        "symptom_categories.csv"
    ]

    missing_files = [f for f in required_files if not (data_dir / f).exists()]
    if missing_files:
        print("\n❌ Отсутствуют необходимые файлы импорта:")
        for f in missing_files:
            print(f"   - {f}")
        print(f"\nПроверьте папку: {data_dir}")
        return 1

    print(f"\n✅ Найдены все необходимые файлы в папке: {data_dir}")

    print("\nИнициализация базы данных...")
    db_service = DatabaseService(Config.DB_PATH)

    try:
        print("Создание структуры базы данных (3НФ)...")
        db_service.create_tables()
        print("Структура базы данных создана")

        print("\nПроверка структуры БД на соответствие критериям:")
        stats = db_service.get_db_stats()

        checks = [
            ("patients" in stats, "Таблица пациентов"),
            ("doctors" in stats, "Таблица врачей"),
            ("diagnoses" in stats, "Таблица диагнозов (МКБ-10)"),
            ("measurements" in stats, "Таблица измерений (временные ряды)"),
            ("prescriptions" in stats, "Таблица назначений"),
            ("complaints" in stats, "Таблица жалоб"),
            ("symptoms" in stats, "Таблица симптомов"),
            ("symptom_categories" in stats, "Таблица категорий симптомов"),
        ]

        all_ok = True
        for check, desc in checks:
            status = "ok" if check else "no ok"
            print(f"   {status} {desc}")
            if not check:
                all_ok = False

        if not all_ok:
            print("\n⚠Некоторые таблицы отсутствуют в структуре БД")
            return 1

        print("\nЗапуск импорта данных из папки 'Импорт'...")
        with db_service.session_scope() as session:
            import_service = ImportService(session, Config())
            result = import_service.import_all()

        print("\n" + "=" * 70)
        print("РЕЗУЛЬТАТЫ ИМПОРТА")
        print("=" * 70)

        if result["success"]:
            stats = result["stats"]
            total_imported = sum(s["imported"] for s in stats.values())
            total_skipped = sum(s["skipped"] for s in stats.values())
            total_errors = sum(s["errors"] for s in stats.values())

            print(f"\n✅ ИМПОРТ ЗАВЕРШЕН УСПЕШНО")
            print(f"\nИмпортировано записей: {total_imported}")
            print(f"Пропущено (дубликаты/ошибки валидации): {total_skipped}")
            print(f"Ошибок: {total_errors}")

            print("\nДетальная статистика:")
            print("-" * 70)
            for entity, s in sorted(stats.items()):
                if s["imported"] > 0 or s["skipped"] > 0 or s["errors"] > 0:
                    print(f"  {entity:25s} | Импортировано: {s['imported']:4d} | "
                          f"Пропущено: {s['skipped']:4d} | Ошибки: {s['errors']:4d}")
            print("-" * 70)

            # Проверка наличия данных после импорта
            print("\nПроверка наличия данных в таблицах:")
            final_stats = db_service.get_db_stats()
            for table, count in final_stats.items():
                if table != "db_size_mb":
                    status = "✅" if count > 0 else "⚠️"
                    print(f"   {status} {table:25s}: {count:5d} записей")

            print(f"\nРазмер базы данных: {final_stats['db_size_mb']:.2f} MB")
            print("\n✨ Модуль А успешно выполнен!")
            return 0
        else:
            print(f"\n❌ ОШИБКА ИМПОРТА: {result['error']}")
            return 1

    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        return 1

    finally:
        db_service.close()


if __name__ == "__main__":
    sys.exit(main())