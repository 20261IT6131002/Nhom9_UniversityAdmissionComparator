
from app.result import ok, fail
from app.repositories import university_repo


_selected_ids = []


def selected_ids():
    return _selected_ids.copy()


def is_selected(uni_id):
    return uni_id in _selected_ids


def count():
    return len(_selected_ids)


def badge_text():
    return f"{count()}/3"


def add(uni_id):
    if is_selected(uni_id):
        return fail(
            "Trường đã có trong danh sách so sánh.",
            toast="info"
        )

    if count() >= 3:
        return fail(
            "Chỉ được so sánh tối đa 3 trường.",
            toast="warning"
        )

    university = university_repo.get_by_id(uni_id)

    if university is None:
        return fail("Không tìm thấy trường.")

    _selected_ids.append(uni_id)

    return ok(
        f"Đã thêm {university['name']} vào danh sách so sánh ({count()}/3)."
    )


def remove(uni_id):
    if is_selected(uni_id):
        _selected_ids.remove(uni_id)

    return ok("Đã xóa trường khỏi danh sách so sánh.")


def clear():
    _selected_ids.clear()
    return ok("Đã xóa tất cả trường khỏi danh sách so sánh.")


def addable_options():
    return [
        (university["_id"], university["name"])
        for university in university_repo.get_all()
        if not is_selected(university["_id"])
    ]


def common_majors():
    universities = university_repo.get_by_ids(selected_ids())

    return sorted({
        major["name"]
        for university in universities
        for major in university.get("majors", [])
    })


def build_table(major_name):
    universities = university_repo.get_by_ids(selected_ids())

    return {
        "state": "need_more" if count() < 2 else "ok",
        "message": (
            "Vui lòng chọn ít nhất 2 trường (tối đa 3 trường)."
            if count() < 2 else "Đang phát triển"
        ),
        "major": major_name,
        "columns": [
            {
                "uni_id": university["_id"],
                "name": university["name"],
                "short": university.get("short", ""),
                "country": university.get("country", "")
            }
            for university in universities
        ],
        "sections": []
    }


def build_chart_data(metric, major_name):
    return {
        "title": "",
        "labels": [],
        "values": [],
        "unit": "",
        "best_index": -1,
        "missing": []
    }


def build_comment(metric, major_name):
    return "Đang phát triển"
