
import sys

from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import MONGO_DB_NAME
from app.db import get_db, close_connection
from app.repositories import user_repo
from app.services import auth_service as auth
from app.services import search_service as search
from app.services import detail_service as detail


def check(name, condition):
    print(f"{name}: {'PASS' if condition else 'FAIL'}")

    if not condition:
        raise AssertionError(name)


def test_auth(email):
    username = "P3 Test"
    password = "Test123456"
    new_password = "New123456"
    question = auth.security_questions()[0]
    answer = "Melbourne"

    result = auth.register(
        username, email, password,
        password, question, answer
    )
    check("Register", result["ok"])

    result = auth.register(
        username, email, password,
        password, question, answer
    )
    check("Duplicate email", not result["ok"])

    user = user_repo.find_by_email(email)

    check(
        "Password hashed",
        bool(user.get("password_hash"))
        and user["password_hash"] != password
        and bool(user.get("salt"))
        and "password" not in user
    )

    check(
        "Security answer hashed",
        bool(user.get("security_answer_hash"))
        and user["security_answer_hash"] != answer
        and bool(user.get("security_answer_salt"))
        and "security_answer" not in user
        and "answer" not in user
    )

    check("Wrong password", not auth.login(email, "Wrong123")["ok"])
    check("Login", auth.login(email, password)["ok"])
    check("Logout", auth.logout()["ok"])

    check(
        "Security question",
        auth.get_security_question(email) == question
    )

    result = auth.reset_password(
        email, "Wrong answer", new_password, new_password
    )
    check("Wrong security answer", not result["ok"])

    result = auth.reset_password(
        email, answer, password, password
    )
    check("Same password", not result["ok"])

    result = auth.reset_password(
        email, "  MELBOURNE  ", new_password, new_password
    )
    check("Reset password", result["ok"])

    check("Old password rejected", not auth.login(email, password)["ok"])
    check("New password accepted", auth.login(email, new_password)["ok"])

    auth.logout()


def test_search():
    keywords = {
        "melbourne": 1,
        "MELBOURNE": 1,
        "uc": 1,
        "CNTT": 5,
        "NUS Singapore": 1,
        "xyz123": 0
    }

    for keyword, expected in keywords.items():
        result = search.search(keyword)

        check(
            f"Search {keyword}",
            result["ok"] and result["data"]["count"] == expected
        )

    check("Empty keyword", not search.search("")["ok"])
    check("Invalid keyword", not search.search("@@@")["ok"])
    check("Quick suggestions", len(search.quick_suggestions()) == 6)


def test_detail():
    university = detail.get_detail("university-of-melbourne")

    check("Get detail", university is not None)
    check("Total majors", len(university["majors"]) == 5)
    check("Filter CNTT", len(detail.filter_majors(university, "CNTT")) == 1)
    check("Filter IELTS", len(detail.filter_majors(university, "IELTS")) > 0)
    check("Filter no match", not detail.filter_majors(university, "xyz123"))
    check("University options", len(detail.list_university_options()) == 5)


def main():
    if MONGO_DB_NAME != "unicompare_p3":
        raise SystemExit("Chi duoc kiem thu tren unicompare_p3.")

    email = f"p3_test_{uuid4().hex}@example.com"

    try:
        print(f"Database: {MONGO_DB_NAME}")

        print("\nAUTH SERVICE")
        test_auth(email)

        print("\nSEARCH SERVICE")
        test_search()

        print("\nDETAIL SERVICE")
        test_detail()

        print("\nALL TESTS PASSED")

    finally:
        try:
            get_db()["users"].delete_one({"email": email})
        finally:
            close_connection()


if __name__ == "__main__":
    main()
