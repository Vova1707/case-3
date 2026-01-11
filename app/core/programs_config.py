"""
Модуль для загрузки конфигурации образовательных программ.

Это делает систему полностью универсальной - можно изменить программы,
количество мест и другие параметры без изменения кода.
"""

import json
import os
from typing import Dict

# Путь к конфигурационному файлу
CONFIG_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "programs_config.json"
)


def load_programs_config() -> Dict[str, int]:
    """
    Загружает конфигурацию программ из JSON файла.

    Returns:
        Словарь {код_программы: количество_мест}
        Например: {"PM": 40, "IVT": 50, "ITSS": 30, "IB": 20}
    """
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # Преобразуем в формат {код: места}
        program_seats = {}
        for code, program_info in config["programs"].items():
            program_seats[code] = program_info["seats"]

        return program_seats

    except FileNotFoundError:
        # Fallback на дефолтные значения, если файл не найден
        print(f"⚠️  Конфигурационный файл {CONFIG_FILE} не найден. Используются значения по умолчанию.")
        return {
            "PM": 40,
            "IVT": 50,
            "ITSS": 30,
            "IB": 20
        }

    except Exception as e:
        print(f"⚠️  Ошибка загрузки конфигурации: {e}. Используются значения по умолчанию.")
        return {
            "PM": 40,
            "IVT": 50,
            "ITSS": 30,
            "IB": 20
        }


def get_program_info(code: str) -> Dict:
    """
    Получает полную информацию о программе по коду.

    Args:
        code: Код программы (например, "PM")

    Returns:
        Словарь с информацией о программе
    """
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return config["programs"].get(code, {})

    except Exception:
        return {}


def get_all_programs() -> Dict:
    """
    Получает информацию обо всех программах.

    Returns:
        Словарь со всеми программами
    """
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return config["programs"]

    except Exception:
        return {}


# Экспортируем для обратной совместимости
PROGRAM_SEATS = load_programs_config()


if __name__ == "__main__":
    # Тест загрузки конфигурации
    print("Загруженная конфигурация программ:")
    print(json.dumps(PROGRAM_SEATS, indent=2, ensure_ascii=False))

    print("\nДетали программы PM:")
    print(json.dumps(get_program_info("PM"), indent=2, ensure_ascii=False))
