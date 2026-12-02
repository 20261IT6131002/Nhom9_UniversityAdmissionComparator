
import argparse
import json
import secrets
import sys

from datetime import datetime, timezone
from pathlib import Path

from pymongo.errors import PyMongoError


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import BASE_DIR, MONGO_DB_NAME, ADMIN_EMAIL, ADMIN_PASSWORD
from app.db import get_db, close_connection
from app.repositories import user_repo
from app.services.auth_service import _hash_secret


def seed_universities():
    path = BASE_DIR / "data" / "seed_universities.json"

    with path.open(encoding="utf-8") as file:
        universities = json.load(file)

    collection = get_db()["universities"]

    for university in universities:
        data = dict(university)
        uni_id = data.pop("_id")
        data.pop("_sample_note", None)

        collection.update_one(
            {"_id": uni_id},
            {"$set": data},
            upsert=True
        )

    print(f"Da nap {len(universities)} truong dai hoc.")


def seed_admin():
    existing = user_repo.find_by_email(ADMIN_EMAIL)

    if existing:
        if existing.get("role") != "admin":
            raise ValueError("Email admin dang thuoc tai khoan thuong.")

        print("Tai khoan admin da ton tai.")
        return

    password_hash, salt = _hash_secret(ADMIN_PASSWORD)

    answer_hash, answer_salt = _hash_secret(
        secrets.token_hex(32)
    )

    admin = {
        "username": "Admin",
        "email": ADMIN_EMAIL,
        "password_hash": password_hash,
        "salt": salt,
        "security_question": "Lien he quan tri vien de khoi phuc mat khau.",
        "security_answer_hash": answer_hash,
        "security_answer_salt": answer_salt,
        "role": "admin",
        "created_at": datetime.now(timezone.utc)
    }

    if not user_repo.create(admin):
        raise ValueError("Khong the tao tai khoan admin.")

    print("Da tao tai khoan admin.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    print(f"Database: {MONGO_DB_NAME}")

    if MONGO_DB_NAME == "unicompare" and not args.yes:
        confirm = input("Nap vao database chung? (y/n): ")

        if confirm.strip().lower() != "y":
            print("Da huy.")
            return

    if not 6 <= len(ADMIN_PASSWORD) <= 50:
        print("Vui long kiem tra ADMIN_PASSWORD trong file .env.")
        return

    try:
        seed_universities()
        seed_admin()

        print("Seed thanh cong!")

    except (PyMongoError, OSError, ValueError, KeyError) as error:
        print(f"Seed that bai: {error}")

    finally:
        close_connection()


if __name__ == "__main__":
    main()
