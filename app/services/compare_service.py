from app import messages as msg
from app.result import ok, fail
from app.repositories import university_repo
from app.utils import (
    fmt_money, fmt_gpa, fmt_ielts,
    fmt_percent, fmt_students,
)


MAX_COMPARE = 3
MIN_COMPARE = 2

_selected_ids = []

# metric -> (trường dữ liệu của ngành, tên hằng tiêu đề, tên hằng nhận xét, đơn vị)
_METRICS = {
    "gpa": ("gpa_min", "COMPARE_CHART_TITLE_GPA", "COMPARE_COMMENT_GPA", "/ 4.0"),
    "ielts": ("ielts_min", "COMPARE_CHART_TITLE_IELTS", "COMPARE_COMMENT_IELTS", ""),
    "tuition": ("tuition_per_year", "COMPARE_CHART_TITLE_TUITION", "COMPARE_COMMENT_TUITION", "USD"),
}


# ---------------------------------------------------------------- trạng thái

def selected_ids():
    return _selected_ids.copy()


def is_selected(uni_id):
    return uni_id in _selected_ids


def count():
    return len(_selected_ids)


def badge_text():
    return f"{count()}/{MAX_COMPARE}"


def add(uni_id):
    university = university_repo.get_by_id(uni_id)

    if university is None:
        return fail(msg.COMPARE_NOT_FOUND)

    name = university["name"]

    if is_selected(uni_id):
        return fail(msg.COMPARE_DUPLICATE.format(name=name), toast="info")

    if count() >= MAX_COMPARE:
        return fail(msg.COMPARE_FULL, toast="warning")

    _selected_ids.append(uni_id)

    return ok(msg.COMPARE_ADDED.format(name=name, count=count()))


def remove(uni_id):
    if not is_selected(uni_id):
        return ok("", toast=None)

    university = university_repo.get_by_id(uni_id)
    name = university["name"] if university else uni_id

    _selected_ids.remove(uni_id)

    return ok(msg.COMPARE_REMOVED.format(name=name))


def clear():
    _selected_ids.clear()
    return ok(msg.COMPARE_CLEARED)


# ------------------------------------------------------------------ dữ liệu

def _selected_universities():
    """Lấy các trường đang chọn; bỏ id của trường đã bị admin xóa."""
    universities = university_repo.get_by_ids(selected_ids())
    alive = {item["_id"] for item in universities}

    _selected_ids[:] = [uni_id for uni_id in _selected_ids if uni_id in alive]

    return universities


def _number(value):
    if value is None or value == "":
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _fmt_sat(value):
    number = _number(value)

    return "—" if number is None else f"{int(number)}+"


def _find_major(university, major_name):
    for major in university.get("majors", []):
        if major.get("name") == major_name:
            return major

    return None


def _best_positions(values, lowest=True):
    """Vị trí các giá trị tốt nhất; bằng nhau thì lấy hết. Cần >= 2 giá trị."""
    numbers = [(i, v) for i, v in enumerate(values) if v is not None]

    if len(numbers) < 2:
        return []

    target = (min if lowest else max)(v for _, v in numbers)

    return [i for i, v in numbers if v == target]


def _join_names(names):
    if len(names) <= 2:
        return " và ".join(names)

    return ", ".join(names[:-1]) + " và " + names[-1]


def _resolve_major(major_name, universities):
    if major_name:
        return major_name

    majors = _major_names(universities)

    return majors[0] if majors else ""


def _major_names(universities):
    return sorted({
        major["name"]
        for university in universities
        for major in university.get("majors", [])
        if major.get("name")
    })


def addable_options():
    return [
        (university["_id"], university["name"])
        for university in university_repo.get_all()
        if not is_selected(university["_id"])
    ]


def common_majors():
    return _major_names(_selected_universities())


# ------------------------------------------------------------------- bảng

def _columns(universities):
    return [
        {
            "uni_id": university["_id"],
            "name": university["name"],
            "short": university.get("short", ""),
            "country": university.get("country", ""),
        }
        for university in universities
    ]


def _cell(text, star=False, tag=None):
    return {"text": text or "—", "star": star, "tag": tag if star else None}


def _row(label, texts, values=None, lowest=True, tag=None):
    best = _best_positions(values, lowest) if values is not None else []

    return {
        "label": label,
        "cells": [
            _cell(text, i in best, tag)
            for i, text in enumerate(texts)
        ],
    }


def build_table(major_name):
    universities = _selected_universities()

    if len(universities) < MIN_COMPARE:
        return {
            "state": "need_more",
            "message": msg.COMPARE_NEED_MORE,
            "major": major_name,
            "columns": _columns(universities),
            "sections": [],
        }

    major_name = _resolve_major(major_name, universities)

    overview = {
        "title": "I. THÔNG TIN TỔNG QUAN TRƯỜNG",
        "rows": [
            _row("Quốc gia", [u.get("country") for u in universities]),
            _row("Loại hình trường", [u.get("type") for u in universities]),
            _row(
                "Xếp hạng thế giới (QS)",
                [f"#{u['qs_rank']}" if u.get("qs_rank") else None for u in universities],
                [_number(u.get("qs_rank")) for u in universities],
                lowest=True, tag="Cao nhất",
            ),
            _row(
                "Tỷ lệ chấp nhận",
                [fmt_percent(u.get("acceptance_rate")) for u in universities],
                [_number(u.get("acceptance_rate")) for u in universities],
                lowest=False, tag="Dễ đậu nhất",
            ),
            _row(
                "Quy mô sinh viên",
                [fmt_students(u.get("students")) for u in universities],
            ),
        ],
    }

    majors = [_find_major(u, major_name) for u in universities]

    def texts(fmt, field, with_currency=False):
        result = []

        for university, major in zip(universities, majors):
            if major is None:
                result.append(msg.COMPARE_NOT_OFFERED)
            elif with_currency:
                result.append(fmt(major.get(field), university.get("currency", "USD")))
            else:
                result.append(fmt(major.get(field)))

        return result

    def values(field):
        return [
            _number(major.get(field)) if major else None
            for major in majors
        ]

    admission = {
        "title": f"II. ĐIỀU KIỆN ĐẦU VÀO THEO NGÀNH: {major_name.upper()}",
        "rows": [
            _row("GPA tối thiểu (thang 4.0)", texts(fmt_gpa, "gpa_min"), values("gpa_min")),
            _row("Chứng chỉ IELTS", texts(fmt_ielts, "ielts_min"), values("ielts_min")),
            _row("Điểm chuẩn SAT", texts(_fmt_sat, "sat_min"), values("sat_min")),
            _row(
                "Học phí ngành / năm",
                texts(fmt_money, "tuition_per_year", with_currency=True),
                values("tuition_per_year"),
                tag="Thấp nhất",
            ),
        ],
    }

    return {
        "state": "ok",
        "message": "",
        "major": major_name,
        "columns": _columns(universities),
        "sections": [overview, admission],
    }


# ---------------------------------------------------------------- biểu đồ

def _empty_chart():
    return {
        "title": "",
        "labels": [],
        "values": [],
        "unit": "",
        "best_index": -1,
        "missing": [],
    }


def _chart_points(metric, major_name, universities):
    """Trả (trường đủ dữ liệu, giá trị, ghi chú thiếu) cho 1 tiêu chí."""
    field = _METRICS[metric][0]

    kept, values, missing = [], [], []

    for university in universities:
        major = _find_major(university, major_name)

        if major is None:
            missing.append(msg.COMPARE_NOT_OFFERED_NOTE.format(name=university["name"]))
            continue

        value = _number(major.get(field))

        if value is None:
            missing.append(msg.COMPARE_NO_DATA_NOTE.format(name=university["name"]))
            continue

        kept.append(university)
        values.append(value)

    return kept, values, missing


def build_chart_data(metric, major_name):
    if metric not in _METRICS:
        return _empty_chart()

    universities = _selected_universities()

    if len(universities) < MIN_COMPARE:
        return _empty_chart()

    major_name = _resolve_major(major_name, universities)

    kept, values, missing = _chart_points(metric, major_name, universities)

    best = _best_positions(values, lowest=True)

    if not best:
        best_index = -1
    elif len(best) == 1:
        best_index = best[0]
    else:
        best_index = best

    _, title_name, _, unit = _METRICS[metric]

    return {
        "title": getattr(msg, title_name).format(major=major_name),
        "labels": [u.get("short") or u["name"] for u in kept],
        "values": values,
        "unit": unit,
        "best_index": best_index,
        "missing": missing,
    }


def build_comment(metric, major_name):
    if metric not in _METRICS:
        return ""

    universities = _selected_universities()

    if len(universities) < MIN_COMPARE:
        return ""

    major_name = _resolve_major(major_name, universities)

    kept, values, _ = _chart_points(metric, major_name, universities)

    best = _best_positions(values, lowest=True)

    if not best:
        return ""

    value = values[best[0]]
    text = fmt_money(value) if metric == "tuition" else format(value, "g")

    return getattr(msg, _METRICS[metric][2]).format(
        names=_join_names([kept[i]["name"] for i in best]),
        value=text,
        major=major_name,
    )