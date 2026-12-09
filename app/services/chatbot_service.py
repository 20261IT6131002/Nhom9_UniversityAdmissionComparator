from pymongo.errors import PyMongoError

from app import messages as msg
from app.result import ok, fail
from app.repositories import university_repo
from app.services import chatbot_parser as parser
from app.utils import fmt_money, fmt_percent, fmt_students


MAX_MESSAGE_LENGTH = 500
MAX_SCHOOLS_SHOWN = 3
MAX_MAJORS_PER_SCHOOL = 2
ALL_MAJORS = "Tất cả các ngành"

_CRITERIA = ("gpa", "ielts", "sat", "budget")


# ------------------------------------------------------------------ context
# context = {"profile": {...}, "school_id": str | None, "pending": dict | None}

def _clean_context(context):
    context = context if isinstance(context, dict) else {}
    profile = context.get("profile")
    pending = context.get("pending")

    return {
        "profile": dict(profile) if isinstance(profile, dict) else {},
        "school_id": context.get("school_id"),
        "pending": dict(pending) if isinstance(pending, dict) else None,
    }


def _answer(text, context):
    return {"text": text, "context": context}


# ----------------------------------------------------------------- định dạng

def _score(value):
    value = float(value)

    return f"{value:.1f}" if value.is_integer() else f"{value:g}"


def _usd(value):
    return f"{float(value):,.0f}"


def _profile_text(profile):
    parts = []

    if profile.get("gpa") is not None:
        parts.append(f"GPA {_score(profile['gpa'])}")

    if profile.get("ielts") is not None:
        parts.append(f"IELTS {_score(profile['ielts'])}")

    if profile.get("sat") is not None:
        parts.append(f"SAT {int(profile['sat'])}")

    if profile.get("majors"):
        parts.append("ngành " + " / ".join(profile["majors"][:2]))

    if profile.get("countries"):
        parts.append("trường ở " + ", ".join(profile["countries"]))

    if profile.get("budget") is not None:
        parts.append(f"ngân sách {_usd(profile['budget'])} USD/năm")

    return ", ".join(parts) or "yêu cầu của bạn"


def _conditions(major, currency):
    parts = []

    if major.get("gpa_min") is not None:
        parts.append(f"GPA tối thiểu {_score(major['gpa_min'])}/4.0")

    if major.get("ielts_min") is not None:
        parts.append(f"IELTS tối thiểu {_score(major['ielts_min'])}")

    if major.get("sat_min") is not None:
        parts.append(f"SAT {int(major['sat_min'])}+")

    if major.get("tuition_per_year") is not None:
        parts.append(f"học phí {fmt_money(major['tuition_per_year'], currency)}/năm")

    return ", ".join(parts) or "chưa có dữ liệu điều kiện"


# ------------------------------------------------------------- lọc và gợi ý

def _major_ok(major, profile):
    majors = profile.get("majors")

    if majors and major.get("name") not in majors:
        return False

    checks = (
        ("gpa", "gpa_min"),
        ("ielts", "ielts_min"),
        ("sat", "sat_min"),
    )

    for key, field in checks:
        if profile.get(key) is not None and major.get(field) is not None:
            if profile[key] < major[field]:
                return False

    budget = profile.get("budget")
    tuition = major.get("tuition_per_year")

    if budget is not None and tuition is not None and budget < tuition:
        return False

    return True


def _in_scope(university, profile, only_ids):
    if only_ids and university["_id"] not in only_ids:
        return False

    countries = profile.get("countries")

    return not countries or university.get("country") in countries


def _filter(profile, universities, only_ids=None):
    matches = []

    for university in universities:
        if not _in_scope(university, profile, only_ids):
            continue

        majors = [
            major for major in university.get("majors", [])
            if _major_ok(major, profile)
        ]

        if majors:
            matches.append((university, majors))

    matches.sort(key=lambda item: (
        item[0].get("qs_rank") is None,
        item[0].get("qs_rank") or 0,
        item[0].get("name", ""),
    ))

    return matches


def _gap_lines(profile, universities, only_ids):
    candidates = [
        (university, major)
        for university in universities
        if _in_scope(university, profile, only_ids)
        for major in university.get("majors", [])
        if not profile.get("majors") or major.get("name") in profile["majors"]
    ]

    def lowest(field):
        values = [
            (major[field], university)
            for university, major in candidates
            if major.get(field) is not None
        ]

        return min(values, key=lambda item: item[0]) if values else None

    lines = []

    gpa, ielts = profile.get("gpa"), profile.get("ielts")
    sat, budget = profile.get("sat"), profile.get("budget")

    low = lowest("gpa_min")
    if gpa is not None and low and gpa < low[0]:
        lines.append(msg.CHATBOT_GAP_GPA.format(
            value=_score(gpa), min=_score(low[0]), school=low[1]["name"]))

    low = lowest("ielts_min")
    if ielts is not None and low and ielts < low[0]:
        lines.append(msg.CHATBOT_GAP_IELTS.format(
            value=_score(ielts), min=_score(low[0]), school=low[1]["name"]))

    low = lowest("sat_min")
    if sat is not None and low and sat < low[0]:
        lines.append(msg.CHATBOT_GAP_SAT.format(
            value=int(sat), min=int(low[0]), school=low[1]["name"]))

    low = lowest("tuition_per_year")
    if budget is not None and low and budget < low[0]:
        lines.append(msg.CHATBOT_GAP_BUDGET.format(
            value=_usd(budget), min=_usd(low[0]), school=low[1]["name"]))

    return lines


def _recommend_text(profile, universities, only_ids=None):
    label = _profile_text(profile)
    matches = _filter(profile, universities, only_ids)

    if not matches:
        lines = [msg.CHATBOT_RECOMMEND_NONE.format(profile=label), ""]
        gaps = _gap_lines(profile, universities, only_ids)

        if gaps:
            lines.append(msg.CHATBOT_GAP_INTRO)
            lines.extend(f"• {line}" for line in gaps)
        else:
            lines.append(msg.CHATBOT_GAP_COMBINED)

        return "\n".join(lines)

    shown = matches[:MAX_SCHOOLS_SHOWN]
    lines = [msg.CHATBOT_RECOMMEND_INTRO.format(profile=label, count=len(shown)), ""]

    for index, (university, majors) in enumerate(shown, 1):
        rank = f", QS #{university['qs_rank']}" if university.get("qs_rank") else ""
        currency = university.get("currency", "USD")

        lines.append(f"{index}. {university['name']} ({university.get('country', '')}{rank})")

        for major in majors[:MAX_MAJORS_PER_SCHOOL]:
            lines.append(f"   • {major['name']}: {_conditions(major, currency)}")

        if len(majors) > MAX_MAJORS_PER_SCHOOL:
            lines.append(f"   • và {len(majors) - MAX_MAJORS_PER_SCHOOL} ngành khác phù hợp")

    if len(matches) > MAX_SCHOOLS_SHOWN:
        lines.extend(["", msg.CHATBOT_RECOMMEND_MORE.format(
            count=len(matches) - MAX_SCHOOLS_SHOWN)])

    return "\n".join(lines)


# ----------------------------------------------------------- hỏi về 1 trường

def _fmt_gpa(value, _currency):
    return f"{_score(value)}/4.0"


def _fmt_ielts(value, _currency):
    return _score(value)


def _fmt_sat(value, _currency):
    return str(int(value))


def _fmt_tuition(value, currency):
    return f"{fmt_money(value, currency)}/năm"


# metric -> (trường ngành, trường chung, nhãn, hàm định dạng)
_FIELD_METRICS = {
    "gpa": ("gpa_min", "gpa_min", "GPA tối thiểu", _fmt_gpa),
    "ielts": ("ielts_min", "ielts_min", "IELTS tối thiểu", _fmt_ielts),
    "sat": ("sat_min", "sat_min", "SAT tối thiểu", _fmt_sat),
    "tuition": ("tuition_per_year", "avg_tuition", "Học phí", _fmt_tuition),
}

_PLAIN_METRICS = {
    "deadline": ("deadline", "hạn nộp hồ sơ", "Hạn nộp hồ sơ"),
    "docs": ("required_docs", "hồ sơ yêu cầu", "Hồ sơ yêu cầu"),
}


def _no_data(label, school):
    return msg.CHATBOT_NO_DATA.format(label=label, school=school)


def _field_text(university, metric, matched):
    major_field, general_field, label, fmt = _FIELD_METRICS[metric]
    name = university["name"]
    currency = university.get("currency", "USD")
    general = university.get("general") or {}

    if matched:
        lines = [
            f"{label} ngành {major['name']} tại {name}: {fmt(major[major_field], currency)}"
            for major in matched if major.get(major_field) is not None
        ]

        return "\n".join(lines) if lines else _no_data(label.lower(), name)

    value = general.get(general_field)

    if value is None:
        return _no_data(label.lower(), name)

    lines = [f"{label} chung của {name}: {fmt(value, currency)}"]

    note = general.get({"gpa": "", "ielts": "ielts_note", "sat": "sat_note"}.get(metric, ""))

    if note:
        lines[0] += f" ({note})"

    per_major = [
        f"• {major['name']}: {fmt(major[major_field], currency)}"
        for major in university.get("majors", [])
        if major.get(major_field) is not None
    ]

    if per_major:
        lines.extend(["Theo từng ngành:", *per_major])

    return "\n".join(lines)


def _overview_text(university):
    name = university["name"]
    general = university.get("general") or {}
    currency = university.get("currency", "USD")

    facts = [university.get("type") or ""]

    if university.get("qs_rank"):
        facts.append(f"xếp hạng QS #{university['qs_rank']}")

    if university.get("acceptance_rate") is not None:
        facts.append(f"tỷ lệ chấp nhận {fmt_percent(university['acceptance_rate'])}")

    if university.get("students"):
        facts.append(f"quy mô {fmt_students(university['students'])} sinh viên")

    lines = [f"{name} ({university.get('country', '')}): " + ", ".join(f for f in facts if f) + "."]

    entry = []

    if general.get("gpa_min") is not None:
        entry.append(f"GPA tối thiểu {_score(general['gpa_min'])}/4.0")

    if general.get("ielts_min") is not None:
        entry.append(f"IELTS tối thiểu {_score(general['ielts_min'])}")

    if general.get("sat_min") is not None:
        entry.append(f"SAT {int(general['sat_min'])}+")

    if general.get("avg_tuition") is not None:
        entry.append(f"học phí trung bình {fmt_money(general['avg_tuition'], currency)}/năm")

    if entry:
        lines.append("Điều kiện chung: " + ", ".join(entry) + ".")

    majors = [major["name"] for major in university.get("majors", []) if major.get("name")]

    if majors:
        lines.append("Các ngành đào tạo: " + ", ".join(majors) + ".")

    lines.extend(["", msg.CHATBOT_OVERVIEW_FOLLOWUP])

    return "\n".join(lines)


def _requirements_text(university, matched):
    name = university["name"]
    currency = university.get("currency", "USD")
    majors = matched or university.get("majors", [])

    lines = [f"Điều kiện đầu vào tại {name}:"]

    for major in majors:
        lines.append(f"• {major['name']}: {_conditions(major, currency)}")

    return "\n".join(lines)


def _info_text(university, metric, major_names):
    name = university["name"]
    majors = university.get("majors", [])
    matched = [m for m in majors if m.get("name") in major_names] if major_names else []

    if major_names and not matched and metric not in _PLAIN_METRICS and metric not in (
        "rank", "acceptance", "students", "majors",
    ):
        return msg.CHATBOT_NO_MAJOR.format(school=name, major=major_names[0])

    if metric in _FIELD_METRICS:
        return _field_text(university, metric, matched)

    if metric in _PLAIN_METRICS:
        field, no_data_label, label = _PLAIN_METRICS[metric]
        value = (university.get("general") or {}).get(field)

        return f"{label} của {name}: {value}" if value else _no_data(no_data_label, name)

    if metric == "rank":
        rank = university.get("qs_rank")

        return f"{name} xếp hạng QS #{rank}." if rank else _no_data("xếp hạng QS", name)

    if metric == "acceptance":
        rate = university.get("acceptance_rate")

        return (
            f"Tỷ lệ chấp nhận của {name}: {fmt_percent(rate)}."
            if rate is not None else _no_data("tỷ lệ chấp nhận", name)
        )

    if metric == "students":
        students = university.get("students")

        return (
            f"Quy mô sinh viên của {name}: {fmt_students(students)}."
            if students else _no_data("quy mô sinh viên", name)
        )

    if metric == "majors":
        names = [m["name"] for m in majors if m.get("name")]

        return (
            f"{name} đào tạo các ngành: " + ", ".join(names) + "."
            if names else _no_data("danh sách ngành", name)
        )

    if metric == "requirements":
        return _requirements_text(university, matched)

    return _overview_text(university)


# ------------------------------------------------------------------ reply

def _invalid_text(invalid):
    templates = {
        "gpa": msg.CHATBOT_INVALID_GPA,
        "ielts": msg.CHATBOT_INVALID_IELTS,
        "sat": msg.CHATBOT_INVALID_SAT,
        "budget": msg.CHATBOT_INVALID_BUDGET,
    }

    lines = [msg.CHATBOT_INVALID_INTRO]

    for key, value in invalid:
        shown = _usd(value) if key == "budget" else _score(value)
        lines.append("• " + templates[key].format(value=shown))

    return "\n".join(lines)


def _find_school(universities, uni_id):
    for university in universities:
        if university["_id"] == uni_id:
            return university

    return None


def _country_names(universities, normalized_names):
    lookup = {
        parser.words_of(u.get("country", "")).strip(): u.get("country")
        for u in universities
    }

    return [lookup[name] for name in normalized_names if name in lookup]


def _merge_profile(context, found, parsed, universities):
    # Từ 2 thông tin trở lên = hồ sơ mới; chỉ 1 thông tin = bổ sung hồ sơ cũ.
    profile = {} if len(found) >= 2 else dict(context["profile"])
    profile.update(found)

    if parsed["majors"]:
        profile["majors"] = parsed["majors"]

    if parsed["countries"]:
        profile["countries"] = _country_names(universities, parsed["countries"])

    return profile


def _has_criteria(profile):
    return any(profile.get(key) is not None for key in _CRITERIA) or bool(
        profile.get("majors") or profile.get("countries")
    )


def reply(message, context=None):
    context = _clean_context(context)
    text = str(message or "").strip()

    if not text:
        return _answer(msg.CHATBOT_EMPTY, context)

    if len(text) > MAX_MESSAGE_LENGTH:
        return _answer(msg.CHATBOT_TOO_LONG.format(limit=MAX_MESSAGE_LENGTH), context)

    try:
        universities = university_repo.get_all()
    except PyMongoError:
        return _answer(msg.DATABASE_UNAVAILABLE, context)

    parsed = parser.parse(text, universities)
    found = {key: parsed[key] for key in _CRITERIA if parsed[key] is not None}
    schools = parsed["schools"]
    metric = parsed["metric"]

    if parsed["invalid"]:
        return _answer(_invalid_text(parsed["invalid"]), context)

    has_signal = bool(
        found or schools or parsed["majors"] or parsed["countries"]
        or metric or parsed["wants_recommend"]
    )

    if parsed["starts_with_greeting"] and not has_signal:
        return _answer(msg.CHATBOT_GREETING, context)

    if schools:
        return _reply_about_schools(context, parsed, found, schools, universities)

    if found or parsed["wants_recommend"] or (
        (parsed["majors"] or parsed["countries"]) and not metric
    ):
        profile = _merge_profile(context, found, parsed, universities)

        if not _has_criteria(profile):
            context["pending"] = {"intent": "profile"}
            return _answer(msg.CHATBOT_ASK_PROFILE, context)

        context["profile"] = profile
        context["pending"] = None

        return _answer(_recommend_text(profile, universities), context)

    if metric:
        school = _find_school(universities, context["school_id"])

        if school is None:
            context["pending"] = {"metric": metric, "majors": parsed["majors"]}
            return _answer(msg.CHATBOT_ASK_SCHOOL, context)

        return _answer(_info_text(school, metric, parsed["majors"]), context)

    return _answer(msg.CHATBOT_OFF_TOPIC, context)


def _reply_about_schools(context, parsed, found, schools, universities):
    pending = context["pending"] or {}
    metric = parsed["metric"] or pending.get("metric")
    majors = parsed["majors"] or pending.get("majors") or []

    if len(schools) > 1:
        context["pending"] = {"metric": metric, "majors": majors}
        names = " hay ".join(school["name"] for school in schools[:MAX_SCHOOLS_SHOWN])

        return _answer(msg.CHATBOT_ASK_ONE_SCHOOL.format(names=names), context)

    school = schools[0]
    context["school_id"] = school["_id"]
    context["pending"] = None

    if found:
        profile = _merge_profile(context, found, parsed, universities)
        context["profile"] = profile

        return _answer(
            _recommend_text(profile, universities, only_ids={school["_id"]}),
            context,
        )

    return _answer(_info_text(school, metric, majors), context)


# ------------------------------------------------------------------ public

def greeting():
    return _answer(msg.CHATBOT_GREETING, _clean_context(None))


def _text(value):
    return str(value or "").strip()


def _form_number(raw):
    """Trả (có_nhập, số hoặc None nếu không đọc được)."""
    if raw is None:
        return False, None

    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return True, float(raw)

    text = str(raw).strip().lower().replace("usd", "").replace("$", "").strip()

    if not text:
        return False, None

    return True, parser.to_number(text)


def recommend(profile):
    profile = profile if isinstance(profile, dict) else {}
    errors = {}
    values = {}

    rules = (
        ("gpa", 0, 4, msg.CHATBOT_FIELD_GPA),
        ("ielts", 0, 9, msg.CHATBOT_FIELD_IELTS),
    )

    for key, low, high, message in rules:
        entered, number = _form_number(profile.get(key))

        if not entered:
            continue

        if number is None:
            errors[key] = msg.CHATBOT_FIELD_NUMBER
        elif not low <= number <= high:
            errors[key] = message
        else:
            values[key] = number

    entered, number = _form_number(profile.get("budget"))

    if entered:
        if number is None:
            errors["budget"] = msg.CHATBOT_FIELD_NUMBER
        elif number <= 0:
            errors["budget"] = msg.CHATBOT_FIELD_BUDGET
        else:
            values["budget"] = number

    if errors:
        return fail(msg.CHATBOT_PROFILE_INVALID, errors=errors, toast="error")

    major = _text(profile.get("major"))

    if major and major != ALL_MAJORS:
        values["majors"] = [major]

    if not values:
        return fail(msg.CHATBOT_PROFILE_EMPTY, toast="warning")

    try:
        universities = university_repo.get_all()
    except PyMongoError:
        return fail(msg.DATABASE_UNAVAILABLE)

    context = _clean_context(None)
    context["profile"] = values

    return ok(
        "",
        data=_answer(_recommend_text(values, universities), context),
        toast=None,
    )


def majors_for_dropdown():
    try:
        universities = university_repo.get_all()
    except PyMongoError:
        return [ALL_MAJORS]

    majors = {
        major["name"]
        for university in universities
        for major in university.get("majors", [])
        if major.get("name")
    }

    return [ALL_MAJORS] + sorted(majors)


def sample_questions():
    return [
        {
            "title": "Hồ sơ tốt",
            "text": "GPA 3.6, IELTS 7.0, ngành CNTT, ngân sách 40000 USD",
            "kind": "happy",
        },
        {
            "title": "Học phí tiết kiệm",
            "text": "GPA 3.8, IELTS 7.5, ngân sách 15000 USD",
            "kind": "happy",
        },
        {
            "title": "Điểm sai thang đo",
            "text": "GPA 5.0, IELTS 10.5, ngân sách -5000 USD",
            "kind": "edge",
        },
        {
            "title": "Không đạt trường nào",
            "text": "GPA 1.8, IELTS 4.5, ngân sách 3000 USD",
            "kind": "edge",
        },
        {
            "title": "Câu hỏi lạc đề",
            "text": "Thời tiết hôm nay thế nào?",
            "kind": "edge",
        },
    ]


def starter_for_school(uni_id):
    try:
        university = university_repo.get_by_id(uni_id)
    except PyMongoError:
        university = None

    if university is None:
        return "Hãy tư vấn cho tôi về các trường đại học."

    return f"Hãy tư vấn cho tôi về {university['name']}."