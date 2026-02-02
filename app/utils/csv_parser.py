import re
from datetime import datetime
from typing import Optional, Union
from dateutils import parser as date_parser


def parse_date(date_str: str) -> Optional[datetime]:
    if not date_str or date_str.strip() == "":
        return None

    date_str = date_str.strip()

    # Список форматов для попытки парсинга
    date_formats = [
        "%d.%m.%Y",
        "%d.%m.%y",
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
    ]

    for fmt in date_formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    try:
        return date_parser.parse(date_str)
    except (ValueError, TypeError):
        return None


def parse_float_safe(value: Union[str, float, int, None]) -> Optional[float]:
    if value is None or value == "":
        return None

    if isinstance(value, (float, int)):
        return float(value)

    value = str(value).strip().replace(",", ".")

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def parse_int_safe(value: Union[str, int, None]) -> Optional[int]:
    if value is None or value == "":
        return None

    if isinstance(value, int):
        return value

    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def normalize_fio(fio_parts: list) -> tuple:
    if not fio_parts:
        return ("", "", "")

    # Удаляем пустые значения и обрезаем пробелы
    parts = [p.strip() if p else "" for p in fio_parts]
    parts = [p for p in parts if p]

    if len(parts) == 0:
        return ("", "", "")
    elif len(parts) == 1:
        return (parts[0], "", "")
    elif len(parts) == 2:
        return (parts[0], parts[1], "")
    else:
        return (parts[0], parts[1], parts[2])


def normalize_email(email: str) -> str:
    if not email:
        return ""
    return email.strip().lower()


def normalize_phone(phone: str) -> str:
    if not phone:
        return ""

    # Удаляем все символы кроме цифр
    return re.sub(r"[^\d]", "", phone)


def parse_severity(severity_str: str) -> str:
    if not severity_str:
        return "умеренная"

    severity_map = {
        "легкая": "легкая",
        "умеренная": "умеренная",
        "тяжелая": "тяжелая",
        "критическая": "критическая",
    }

    normalized = severity_str.strip().lower()
    return severity_map.get(normalized, "умеренная")