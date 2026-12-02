
import hashlib
import hmac
import json
import re
import secrets

from datetime import datetime, timezone

from pymongo.errors import PyMongoError

from app import messages, session
from app.config import BASE_DIR
from app.repositories import user_repo
from app.result import ok, fail


# ==========================================
# CONFIGURATION
# ==========================================

PBKDF2_ITERATIONS = 600_000

EMAIL_PATTERN = re.compile(
    r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
)

REMEMBER_FILE = BASE_DIR / ".remember.json"


# ==========================================
# SECURITY QUESTIONS
# ==========================================

_SECURITY_QUESTIONS = [
    "Tên thú cưng đầu tiên của bạn là gì?",
    "Trường tiểu học của bạn tên gì?",
    "Món ăn yêu thích nhất của bạn là gì?",
    "Thành phố nơi bạn sinh ra?",
]


def security_questions():
    return list(_SECURITY_QUESTIONS)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def _text(value):
    if value is None:
        return ""

    return str(value)


def _normalize_email(email):
    return _text(email).strip().lower()


def _normalize_answer(answer):
    return _text(answer).strip().lower()


def _valid_email(email):
    return (
        len(email) <= 255
        and bool(EMAIL_PATTERN.fullmatch(email))
    )


def _hash_secret(value):
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        value.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS
    )

    return digest.hex(), salt.hex()


def _verify_secret(value, stored_hash, stored_salt):
    if not stored_hash or not stored_salt:
        return False

    try:
        salt = bytes.fromhex(stored_salt)
        expected_hash = bytes.fromhex(stored_hash)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            value.encode("utf-8"),
            salt,
            PBKDF2_ITERATIONS
        )

        return hmac.compare_digest(
            actual_hash,
            expected_hash
        )

    except (ValueError, TypeError):
        return False


def _validation_fail(errors):
    return fail(
        message=messages.AUTH_VALIDATION_FAILED,
        errors=errors,
        toast="error"
    )


# ==========================================
# REGISTER
# ==========================================

def register(username, email, password, confirm, question, answer):

    username = _text(username).strip()
    email = _normalize_email(email)
    password = _text(password)
    confirm = _text(confirm)
    question = _text(question).strip()
    answer = _text(answer).strip()

    errors = {}

    if not username:
        errors["username"] = messages.USERNAME_REQUIRED

    elif not 2 <= len(username) <= 100:
        errors["username"] = messages.USERNAME_LENGTH

    if not email:
        errors["email"] = messages.EMAIL_REQUIRED

    elif not _valid_email(email):
        errors["email"] = messages.EMAIL_INVALID

    if not password:
        errors["password"] = messages.PASSWORD_REQUIRED

    elif not 6 <= len(password) <= 50:
        errors["password"] = messages.PASSWORD_LENGTH

    if not confirm:
        errors["confirm"] = messages.CONFIRM_REQUIRED

    elif password != confirm:
        errors["confirm"] = messages.PASSWORD_MISMATCH

    if question not in _SECURITY_QUESTIONS:
        errors["question"] = messages.SECURITY_QUESTION_REQUIRED

    if not answer:
        errors["answer"] = messages.SECURITY_ANSWER_REQUIRED

    elif len(answer) > 255:
        errors["answer"] = messages.SECURITY_ANSWER_TOO_LONG

    if errors:
        return _validation_fail(errors)

    try:
        if user_repo.find_by_email(email):
            return fail(
                messages.REGISTER_EMAIL_EXISTS,
                errors={
                    "email": messages.REGISTER_EMAIL_EXISTS
                },
                toast="error"
            )

        password_hash, salt = _hash_secret(password)

        answer_hash, answer_salt = _hash_secret(
            _normalize_answer(answer)
        )

        user = {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "salt": salt,
            "security_question": question,
            "security_answer_hash": answer_hash,
            "security_answer_salt": answer_salt,
            "role": "user",
            "created_at": datetime.now(timezone.utc)
        }

        user_id = user_repo.create(user)

        if not user_id:
            return fail(
                messages.REGISTER_EMAIL_EXISTS,
                errors={
                    "email": messages.REGISTER_EMAIL_EXISTS
                },
                toast="error"
            )

        return ok(
            messages.REGISTER_SUCCESS,
            data={"user_id": user_id},
            toast="success"
        )

    except PyMongoError:
        return fail(
            messages.DATABASE_UNAVAILABLE,
            toast="error"
        )


# ==========================================
# LOGIN
# ==========================================

def login(email, password):

    email = _normalize_email(email)
    password = _text(password)

    errors = {}

    if not email:
        errors["email"] = messages.EMAIL_REQUIRED

    elif not _valid_email(email):
        errors["email"] = messages.EMAIL_INVALID

    if not password:
        errors["password"] = messages.PASSWORD_REQUIRED

    if errors:
        return _validation_fail(errors)

    try:
        user = user_repo.find_by_email(email)

        if not user or not _verify_secret(
            password,
            user.get("password_hash"),
            user.get("salt")
        ):
            return fail(
                messages.LOGIN_INVALID_CREDENTIALS,
                toast="error"
            )

        if not session.login(user):
            return fail(
                messages.LOGIN_INVALID_CREDENTIALS,
                toast="error"
            )

        return ok(
            messages.LOGIN_SUCCESS,
            data=dict(session.current_user),
            toast="success"
        )

    except PyMongoError:
        return fail(
            messages.DATABASE_UNAVAILABLE,
            toast="error"
        )


# ==========================================
# FORGOT PASSWORD - GET SECURITY QUESTION
# ==========================================

def get_security_question(email):

    email = _normalize_email(email)

    if not _valid_email(email):
        return None

    try:
        user = user_repo.find_by_email(email)

        if not user:
            return None

        return user.get("security_question")

    except PyMongoError:
        return None


# ==========================================
# RESET PASSWORD
# ==========================================

def reset_password(email, answer, new_password, confirm):

    email = _normalize_email(email)
    answer = _text(answer).strip()
    new_password = _text(new_password)
    confirm = _text(confirm)

    errors = {}

    if not email:
        errors["email"] = messages.FORGOT_EMAIL_REQUIRED

    elif not _valid_email(email):
        errors["email"] = messages.FORGOT_EMAIL_INVALID

    if not answer:
        errors["answer"] = messages.RESET_ANSWER_REQUIRED

    elif len(answer) > 255:
        errors["answer"] = messages.SECURITY_ANSWER_TOO_LONG

    if not new_password:
        errors["new_password"] = messages.NEW_PASSWORD_REQUIRED

    elif not 6 <= len(new_password) <= 50:
        errors["new_password"] = messages.NEW_PASSWORD_LENGTH

    if not confirm:
        errors["confirm"] = messages.NEW_PASSWORD_CONFIRM_REQUIRED

    elif new_password != confirm:
        errors["confirm"] = messages.NEW_PASSWORD_CONFIRM_MISMATCH

    if errors:
        return _validation_fail(errors)

    try:
        user = user_repo.find_by_email(email)

        if not user:
            return fail(
                messages.FORGOT_EMAIL_NOT_FOUND,
                errors={
                    "email": messages.FORGOT_EMAIL_NOT_FOUND
                },
                toast="error"
            )

        answer_valid = _verify_secret(
            _normalize_answer(answer),
            user.get("security_answer_hash"),
            user.get("security_answer_salt")
        )

        if not answer_valid:
            return fail(
                messages.RESET_ANSWER_INVALID,
                errors={
                    "answer": messages.RESET_ANSWER_INVALID
                },
                toast="error"
            )

        if _verify_secret(
            new_password,
            user.get("password_hash"),
            user.get("salt")
        ):
            return fail(
                messages.NEW_PASSWORD_SAME,
                errors={
                    "new_password": messages.NEW_PASSWORD_SAME
                },
                toast="error"
            )

        new_hash, new_salt = _hash_secret(new_password)

        updated = user_repo.update_password(
            email,
            new_hash,
            new_salt
        )

        if not updated:
            return fail(
                messages.RESET_UPDATE_FAILED,
                toast="error"
            )

        return ok(
            messages.RESET_PASSWORD_SUCCESS,
            toast="success"
        )

    except PyMongoError:
        return fail(
            messages.DATABASE_UNAVAILABLE,
            toast="error"
        )


# ==========================================
# LOGOUT
# ==========================================

def logout():

    session.logout()

    return ok(
        messages.LOGOUT_SUCCESS,
        toast="info"
    )


# ==========================================
# REMEMBER EMAIL
# ==========================================

def remember_email(email_or_None):

    email = _normalize_email(email_or_None)

    if not email:
        try:
            REMEMBER_FILE.unlink(missing_ok=True)
        except OSError:
            pass

        return None

    if not _valid_email(email):
        return None

    try:
        REMEMBER_FILE.write_text(
            json.dumps(
                {"email": email},
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        return email

    except OSError:
        return None


def remembered_email():

    try:
        if not REMEMBER_FILE.exists():
            return None

        data = json.loads(
            REMEMBER_FILE.read_text(encoding="utf-8")
        )

        email = _normalize_email(data.get("email"))

        if _valid_email(email):
            return email

        return None

    except (OSError, ValueError, TypeError):
        return None
