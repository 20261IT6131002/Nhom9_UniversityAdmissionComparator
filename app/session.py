
current_user = None


def login(user):
    global current_user

    if not isinstance(user, dict) or not user:
        return False

    excluded_fields = {
        "password",
        "password_hash",
        "salt",
        "confirm",
        "answer",
        "security_answer_hash",
        "security_answer_salt",
    }

    current_user = {
        key: value
        for key, value in user.items()
        if key not in excluded_fields
    }

    return True


def logout():
    global current_user
    current_user = None


def is_logged_in():
    return current_user is not None


def is_admin():
    return (
        current_user is not None
        and current_user.get("role") == "admin"
    )
