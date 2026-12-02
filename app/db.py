
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import MONGO_URI, MONGO_DB_NAME, validate_config


_client = None
_db = None


def get_db():
    global _client, _db

    if _db is not None:
        return _db

    validate_config()

    _client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
    )

    _db = _client[MONGO_DB_NAME]

    return _db


def check_connection():
    try:
        db = get_db()
        db.command("ping")
        return True

    except (PyMongoError, ValueError):
        close_connection()
        return False


def close_connection():
    global _client, _db

    if _client is not None:
        _client.close()

    _client = None
    _db = None
