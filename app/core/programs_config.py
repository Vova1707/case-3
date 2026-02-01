import json
import os
from typing import Dict

CONFIG_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "programs_config.json"
)


def load_programs_config() -> Dict[str, int]:
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)

        program_seats = {}
        for code, program_info in config["programs"].items():
            program_seats[code] = program_info["seats"]

        return program_seats

    except FileNotFoundError:
        return {"PM": 40, "IVT": 50, "ITSS": 30, "IB": 20}

    except Exception:
        return {"PM": 40, "IVT": 50, "ITSS": 30, "IB": 20}


def get_program_info(code: str) -> Dict:
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config["programs"].get(code, {})
    except Exception:
        return {}


def get_all_programs() -> Dict:
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config["programs"]
    except Exception:
        return {}


PROGRAM_SEATS = load_programs_config()
