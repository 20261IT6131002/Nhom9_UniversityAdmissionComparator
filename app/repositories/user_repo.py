
from pymongo.errors import DuplicateKeyError

from app.db import get_db


def _get_collection():
    collection = get_db()["users"]
    collection.create_index("email", unique=True)
    return collection


def find_by_email(email):
    email = (email or "").strip().lower()

    if not email:
        return None

    return _get_collection().find_one({
        "email": email
    })


def find_by_username(username):
    username = (username or "").strip()

    if not username:
        return None

    return _get_collection().find_one({
        "username": username
    })


def create(user):
    data = dict(user)

    data["username"] = str(
        data.get("username", "")
    ).strip()

    data["email"] = str(
        data.get("email", "")
    ).strip().lower()

    try:
        result = _get_collection().insert_one(data)
        return str(result.inserted_id)

    except DuplicateKeyError:
        return ""


def update_password(email, hash, salt):
    email = (email or "").strip().lower()

    if not email:
        return False

    result = _get_collection().update_one(
        {"email": email},
        {
            "$set": {
                "password_hash": hash,
                "salt": salt
            }
        }
    )

    return result.matched_count > 0
