
import re
import unicodedata


def normalize(text):
    if text is None:
        return ""

    text = str(text).replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    return " ".join(text.lower().split())


def _format_number(value):
    if value is None or value == "":
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    return f"{number:,.2f}".rstrip("0").rstrip(".")


def fmt_money(value, currency="USD"):
    number = _format_number(value)

    if number is None:
        return "—"

    if currency == "USD":
        return f"${number}"

    return f"{number} {currency}"


def fmt_gpa(value):
    number = _format_number(value)

    if number is None:
        return "—"

    return f"{number} / 4.0"


def fmt_ielts(value):
    number = _format_number(value)

    if number is None:
        return "—"

    return f"IELTS {number}"


def fmt_sat(value):
    number = _format_number(value)

    if number is None:
        return "—"

    return f"{number}+"


def fmt_percent(value):
    number = _format_number(value)

    if number is None:
        return "—"

    return f"{number}%"


def fmt_students(value):
    number = _format_number(value)

    if number is None:
        return "—"

    return f"{int(float(number.replace(',', ''))):,}+"


def make_slug(text):
    text = normalize(text)
    text = re.sub(r"[^a-z0-9]+", "-", text)

    return text.strip("-")
