
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)

MONGO_URI = os.getenv("MONGO_URI", "").strip()
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "unicompare").strip()

ADMIN_EMAIL = os.getenv(
    "ADMIN_EMAIL", "admin@unicompare.local"
).strip().lower()

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()


def validate_config():
    if not MONGO_URI:
        raise ValueError(
            "Thieu MONGO_URI. Vui long kiem tra file .env."
        )

    if "username:password" in MONGO_URI:
        raise ValueError(
            "Ban chua thay chuoi ket noi MongoDB mau bang chuoi that."
        )

    if not MONGO_DB_NAME:
        raise ValueError(
            "MONGO_DB_NAME khong duoc de trong."
        )
