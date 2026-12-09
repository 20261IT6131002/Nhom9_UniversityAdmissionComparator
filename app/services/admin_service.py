from pymongo.errors import PyMongoError

from app import messages as msg
from app.result import ok, fail
from app.repositories import university_repo
from app.utils import normalize, make_slug


# (khóa lỗi, tên trường, nhỏ nhất, lớn nhất, bắt buộc là số nguyên)
_TOP_RULES = [
    ("qs_rank", "qs_rank", 1, None, True),
    ("founded", "founded", 1, None, True),
    ("students", "students", 0, None, True),
    ("acceptance_rate", "acceptance_rate", 0, 100, False),
]

_GENERAL_RULES = [
    ("gpa_min", "gpa_min", 0, 4, False),
    ("ielts_min", "ielts_min", 0, 9, False),
    ("sat_min", "sat_min", 400, 1600, True),
    ("avg_tuition", "avg_tuition", 0, None, False),
]

_MAJOR_RULES = [
    ("gpa_min", "gpa_min", 0, 4, False),
    ("ielts_min", "ielts_min", 0, 9, False),
    ("sat_min", "sat_min", 400, 1600, True),
    ("tuition_per_year", "tuition_per_year", 0, None, False),
]

_REQUIRED_FIELDS = [
    ("name", "Tên trường"),
    ("country", "Quốc gia"),
    ("location", "Địa điểm"),
    ("overview", "Giới thiệu về trường"),
]

_SHORT_SKIP_WORDS = {"of", "the", "and", "for", "de", "la"}


# ------------------------------------------------------------- tiện ích

def _text(value):
    return str(value or "").strip()


def _parse_number(value, integer=False):
    """Trả (hợp lệ, số). Ô trống là hợp lệ và cho số None."""
    if value is None:
        return True, None

    if isinstance(value, bool):
        return False, None

    if isinstance(value, (int, float)):
        number = float(value)
    else:
        raw = str(value).strip().replace(",", "")

        if not raw:
            return True, None

        try:
            number = float(raw)
        except ValueError:
            return False, None

    if number != number or number in (float("inf"), float("-inf")):
        return False, None

    if integer and not number.is_integer():
        return False, None

    return True, int(number) if number.is_integer() else number


def _number_error(value, low, high, integer):
    valid, number = _parse_number(value, integer)

    if not valid:
        return True

    if number is None:
        return False

    if low is not None and number < low:
        return True

    return high is not None and number > high


def _clean_number(value, integer=False):
    return _parse_number(value, integer)[1]


def _valid_url(value):
    text = _text(value)

    if not text:
        return True

    lower = text.lower()

    for prefix in ("http://", "https://"):
        if lower.startswith(prefix) and len(text) > len(prefix):
            return " " not in text

    return False


def _make_short(name):
    words = [
        word for word in _text(name).split()
        if word[:1].isalpha() and word.lower() not in _SHORT_SKIP_WORDS
    ]

    if len(words) < 2:
        return _text(name)

    return "".join(word[0] for word in words).upper()[:6]


def _unique_id(name):
    base = make_slug(name) or "university"
    candidate = base
    number = 2

    while university_repo.get_by_id(candidate) is not None:
        candidate = f"{base}-{number}"
        number += 1

    return candidate


def _find_duplicate(name, exclude_id=None):
    wanted = normalize(name)

    for university in university_repo.get_all():
        if exclude_id is not None and university["_id"] == exclude_id:
            continue

        if normalize(university.get("name")) == wanted:
            return university

    return None


# ----------------------------------------------------------- chỉ đọc

def list_all():
    try:
        universities = university_repo.get_all()
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    return ok(
        msg.ADMIN_EMPTY_LIST if not universities else "",
        data=universities,
        toast=None,
    )


def search(keyword):
    keyword = _text(keyword)

    if not keyword:
        return list_all()

    try:
        wanted = normalize(keyword)

        universities = [
            university for university in university_repo.get_all()
            if wanted in normalize(university.get("name"))
            or wanted in normalize(university.get("country"))
        ]
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    return ok(
        "" if universities else msg.ADMIN_SEARCH_EMPTY.format(keyword=keyword),
        data=universities,
        toast=None,
    )


def get_for_edit(uni_id):
    try:
        return university_repo.get_by_id(uni_id)
    except PyMongoError:
        return None


# ----------------------------------------------------------- kiểm tra

def validate(data):
    """Kiểm tra định dạng; trả {khóa_ô: lỗi}. Rỗng là hợp lệ.

    Việc kiểm tra tên trùng nằm trong create() và update(), vì cần biết
    đang thêm mới hay sửa trường nào.
    """
    errors = {}
    data = data if isinstance(data, dict) else {}
    general = data.get("general")
    general = general if isinstance(general, dict) else {}

    for key, label in _REQUIRED_FIELDS:
        if not _text(data.get(key)):
            errors[key] = msg.ADMIN_FIELD_REQUIRED.format(field=label)

    for key in ("website", "image_url"):
        if not _valid_url(data.get(key)):
            errors[key] = msg.ADMIN_URL_INVALID

    for key, field, low, high, integer in _TOP_RULES:
        if _number_error(data.get(field), low, high, integer):
            errors[key] = msg.ADMIN_NUMBER_INVALID

    for key, field, low, high, integer in _GENERAL_RULES:
        if _number_error(general.get(field), low, high, integer):
            errors[key] = msg.ADMIN_NUMBER_INVALID

    majors = data.get("majors")
    majors = [m for m in majors if isinstance(m, dict)] if isinstance(majors, list) else []

    if not majors:
        errors["majors"] = msg.ADMIN_MAJOR_MIN

    for index, major in enumerate(majors):
        if not _text(major.get("name")):
            errors[f"majors.{index}.name"] = msg.ADMIN_MAJOR_NAME_REQUIRED

        for key, field, low, high, integer in _MAJOR_RULES:
            if _number_error(major.get(field), low, high, integer):
                errors[f"majors.{index}.{key}"] = msg.ADMIN_NUMBER_INVALID

    return errors


# ------------------------------------------------------ dựng dữ liệu lưu

def _build_fields(data):
    """Chỉ gồm các trường CÓ trên form admin, đã làm sạch."""
    general = data.get("general") if isinstance(data.get("general"), dict) else {}

    majors = []

    for major in data.get("majors") or []:
        if not isinstance(major, dict):
            continue

        majors.append({
            "name": _text(major.get("name")),
            "faculty": _text(major.get("faculty")),
            "gpa_min": _clean_number(major.get("gpa_min")),
            "ielts_min": _clean_number(major.get("ielts_min")),
            "ielts_note": _text(major.get("ielts_note")),
            "sat_min": _clean_number(major.get("sat_min"), True),
            "sat_note": _text(major.get("sat_note")),
            "tuition_per_year": _clean_number(major.get("tuition_per_year")),
        })

    return {
        "name": _text(data.get("name")),
        "country": _text(data.get("country")),
        "location": _text(data.get("location")),
        "type": _text(data.get("type")),
        "qs_rank": _clean_number(data.get("qs_rank"), True),
        "website": _text(data.get("website")),
        "image_url": _text(data.get("image_url")),
        "founded": _clean_number(data.get("founded"), True),
        "students": _clean_number(data.get("students"), True),
        "acceptance_rate": _clean_number(data.get("acceptance_rate")),
        "overview": _text(data.get("overview")),
        "general": {
            "gpa_min": _clean_number(general.get("gpa_min")),
            "ielts_min": _clean_number(general.get("ielts_min")),
            "ielts_note": _text(general.get("ielts_note")),
            "sat_min": _clean_number(general.get("sat_min"), True),
            "sat_note": _text(general.get("sat_note")),
            "avg_tuition": _clean_number(general.get("avg_tuition")),
            "deadline": _text(general.get("deadline")),
        },
        "majors": majors,
    }


def _invalid_result(errors):
    return fail(msg.ADMIN_FORM_INVALID, errors=errors)


# ------------------------------------------------------------- ghi dữ liệu

def create(data):
    errors = validate(data)

    if errors:
        return _invalid_result(errors)

    fields = _build_fields(data)

    try:
        if _find_duplicate(fields["name"]) is not None:
            return fail(
                msg.ADMIN_NAME_EXISTS_CREATE,
                errors={"name": msg.ADMIN_NAME_EXISTS_CREATE},
            )

        document = dict(fields)
        document["_id"] = _unique_id(fields["name"])
        document["short"] = _make_short(fields["name"])
        document["aliases"] = []
        document["currency"] = "USD"
        document["general"]["required_docs"] = ""

        new_id = university_repo.add(document)
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    return ok(
        msg.ADMIN_CREATED.format(name=fields["name"]),
        data={"_id": new_id},
    )


def update(uni_id, data):
    errors = validate(data)

    if errors:
        return _invalid_result(errors)

    fields = _build_fields(data)

    try:
        existing = university_repo.get_by_id(uni_id)

        if existing is None:
            return fail(msg.ADMIN_NOT_FOUND)

        if _find_duplicate(fields["name"], exclude_id=uni_id) is not None:
            return fail(
                msg.ADMIN_NAME_EXISTS_UPDATE,
                errors={"name": msg.ADMIN_NAME_EXISTS_UPDATE},
            )

        # Giữ lại các ô trong general mà form không có (required_docs...).
        merged_general = dict(existing.get("general") or {})
        merged_general.update(fields["general"])
        fields["general"] = merged_general

        changed = {
            key: value for key, value in fields.items()
            if existing.get(key) != value
        }

        if not changed:
            return ok(msg.ADMIN_NO_CHANGES, toast="info")

        university_repo.update(uni_id, changed)
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    return ok(msg.ADMIN_UPDATED.format(name=fields["name"]))


def delete(uni_id):
    try:
        existing = university_repo.get_by_id(uni_id)

        if existing is None:
            return fail(msg.ADMIN_NOT_FOUND)

        university_repo.delete(uni_id)
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    return ok(msg.ADMIN_DELETED.format(name=existing.get("name", "")))