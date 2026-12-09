"""Bộ phân tích câu hỏi của chatbot (rule-based, offline).

File này KHÔNG đụng database: nhận chữ và danh sách trường (đã lấy từ DB),
trả về những gì tìm được trong câu. chatbot_service.py quyết định trả lời gì.
"""

import re

from app.utils import normalize


_NUM = r"(-?\d+(?:[.,]\d+)*)"

_GPA_RE = re.compile(r"\bgpa\b[^\d\-]{0,6}" + _NUM)
_IELTS_RE = re.compile(r"\bielts\b[^\d\-]{0,6}" + _NUM)
_SAT_RE = re.compile(r"\bsat\b[^\d\-]{0,6}" + _NUM)

# ngân sách: (1) sau chữ "ngân sách", (2) số kèm USD, (3) $ rồi số
_BUDGET_RES = [
    re.compile(
        r"(?:ngan sach|budget|hoc phi toi da|chi phi toi da)[^\d\-$]{0,20}"
        r"(-?)\s*\$?\s*(\d+(?:[.,]\d+)*)\s*(k\b|nghin\b|ngan\b)?"
    ),
    re.compile(
        r"(-?)\s*(\d+(?:[.,]\d+)*)\s*(k\b|nghin\b|ngan\b)?\s*"
        r"(?:usd|dollars?|do la)"
    ),
    re.compile(r"\$\s*(-?)\s*(\d+(?:[.,]\d+)*)\s*(k\b)?"),
]

GREETING_WORDS = {"xin", "chao", "hello", "hi", "hey", "alo", "helo"}

_RECOMMEND_PHRASES = [
    "goi y", "phu hop", "tu van", "nen chon", "truong nao",
    "tim truong", "vao duoc", "du dieu kien", "dau duoc",
]

# (tên tiêu chí, các cụm từ khóa); cụm đứng trước được ưu tiên
_METRIC_PHRASES = [
    ("tuition", ["hoc phi", "chi phi", "tien hoc"]),
    ("deadline", ["han nop", "han chot", "deadline", "nop ho so"]),
    ("docs", ["ho so yeu cau", "yeu cau ho so", "giay to", "can nop gi"]),
    ("acceptance", ["ty le chap nhan", "ty le dau", "ty le do"]),
    ("rank", ["xep hang", "thu hang", " qs "]),
    ("students", ["quy mo", "sinh vien"]),
    ("majors", ["nganh nao", "nhung nganh", "danh sach nganh", "dao tao nganh gi"]),
    ("ielts", ["ielts", "tieng anh"]),
    ("sat", [" sat "]),
    ("gpa", [" gpa ", "diem trung binh"]),
    ("requirements", ["dieu kien", "yeu cau dau vao"]),
]

# từ người dùng hay gõ -> các mảnh chữ (không dấu) cần có trong tên ngành
_MAJOR_ALIASES = {
    "cntt": ["may tinh", "cntt", "cong nghe thong tin"],
    "cong nghe thong tin": ["may tinh", "cntt", "cong nghe thong tin"],
    "khoa hoc may tinh": ["may tinh", "cntt"],
    "computer science": ["may tinh", "cntt"],
    "lap trinh": ["may tinh", "cntt"],
    "tai chinh": ["tai chinh", "thuong mai", "kinh doanh"],
    "thuong mai": ["tai chinh", "thuong mai", "kinh doanh"],
    "kinh doanh": ["tai chinh", "thuong mai", "kinh doanh"],
    "kinh te": ["tai chinh", "thuong mai", "kinh doanh", "kinh te"],
    "finance": ["tai chinh", "thuong mai"],
    "business": ["thuong mai", "kinh doanh"],
    "y khoa": ["y khoa"],
    "y hoc": ["y khoa", "y sinh"],
    "bac si": ["y khoa"],
    "medicine": ["y khoa"],
    "kien truc": ["kien truc", "thiet ke"],
    "thiet ke": ["thiet ke", "kien truc"],
    "dien tu": ["dien tu"],
    "co khi": ["co khi"],
}

_GENERIC_NAME_WORDS = {
    "university", "national", "institute", "college", "technology",
    "school", "state", "federal",
}


def words_of(text):
    """Chữ không dấu, chỉ còn chữ-số, bọc khoảng trắng hai đầu: ' a b c '."""
    cleaned = re.sub(r"[^a-z0-9]+", " ", normalize(text)).strip()

    return f" {cleaned} "


def _has(words, phrase):
    phrase = phrase if phrase.startswith(" ") else f" {phrase} "

    if not phrase.endswith(" "):
        phrase += " "

    return phrase in words


def to_number(raw):
    """'3,6' -> 3.6; '40.000' -> 40000. Không đọc được thì trả None."""
    text = str(raw).strip()

    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", text):
        text = re.sub(r"[.,]", "", text)
    else:
        text = text.replace(",", ".")

    try:
        return float(text)
    except ValueError:
        return None


def _first_number(pattern, norm):
    match = pattern.search(norm)

    return to_number(match.group(1)) if match else None


def _find_budget(norm):
    for pattern in _BUDGET_RES:
        match = pattern.search(norm)

        if not match:
            continue

        number = to_number(match.group(2))

        if number is None:
            continue

        if match.group(3):
            number *= 1000

        return -number if match.group(1) == "-" else number

    return None


def school_keys(university, country_words):
    keys = set()
    name_words = words_of(university.get("name", "")).split()

    keys.add(" ".join(name_words))

    for alias in university.get("aliases", []):
        key = words_of(alias).strip()

        if len(key.replace(" ", "")) >= 3:
            keys.add(key)

    short = words_of(university.get("short", "")).strip()

    if len(short.replace(" ", "")) >= 3:
        keys.add(short)

    for word in name_words:
        if (
            len(word) >= 5
            and word not in _GENERIC_NAME_WORDS
            and word not in country_words
        ):
            keys.add(word)

    return {key for key in keys if key}


def detect_schools(words, universities):
    country_words = {
        words_of(u.get("country", "")).strip()
        for u in universities
    }

    return [
        u for u in universities
        if any(_has(words, key) for key in school_keys(u, country_words))
    ]


def detect_countries(words, universities):
    found = []

    for university in universities:
        country = words_of(university.get("country", "")).strip()

        if country and _has(words, country) and country not in found:
            found.append(country)

    return found


def detect_majors(words, universities):
    names = {
        major["name"]
        for university in universities
        for major in university.get("majors", [])
        if major.get("name")
    }

    keyed = {name: words_of(name).strip() for name in names}
    found = {name for name, key in keyed.items() if key and _has(words, key)}

    for term, needles in _MAJOR_ALIASES.items():
        if not _has(words, term):
            continue

        for name, key in keyed.items():
            if any(needle in key for needle in needles):
                found.add(name)

    return sorted(found)


def detect_metric(words):
    for metric, phrases in _METRIC_PHRASES:
        if any(_has(words, phrase) for phrase in phrases):
            return metric

    return None


def parse(text, universities):
    norm = normalize(text)
    words = words_of(text)

    found = {
        "gpa": _first_number(_GPA_RE, norm),
        "ielts": _first_number(_IELTS_RE, norm),
        "sat": _first_number(_SAT_RE, norm),
        "budget": _find_budget(norm),
    }

    ranges = {
        "gpa": (0, 4),
        "ielts": (0, 9),
        "sat": (400, 1600),
    }

    invalid = []

    for key, value in found.items():
        if value is None:
            continue

        if key == "budget":
            bad = value <= 0
        else:
            low, high = ranges[key]
            bad = not low <= value <= high

        if bad:
            invalid.append((key, value))
            found[key] = None

    first_word = words.split()[:1]

    return {
        **found,
        "invalid": invalid,
        "majors": detect_majors(words, universities),
        "schools": detect_schools(words, universities),
        "countries": detect_countries(words, universities),
        "metric": detect_metric(words),
        "wants_recommend": any(_has(words, p) for p in _RECOMMEND_PHRASES),
        "starts_with_greeting": bool(first_word and first_word[0] in GREETING_WORDS),
    }