import sys

from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import MONGO_DB_NAME
from app.db import close_connection
from app.repositories import university_repo
from app.services import admin_service as admin
from app.services import chatbot_service as chatbot
from app.services import compare_service as compare


SEED_IDS = [
    "university-of-toronto",
    "university-of-tokyo",
    "national-university-of-singapore",
]
MAJOR = "Khoa học Máy tính & CNTT"


def check(name, condition):
    print(f"{name}: {'PASS' if condition else 'FAIL'}")

    if not condition:
        raise AssertionError(name)


def show(title, text):
    print(f"\n--- {title}")
    print(text)


def test_compare():
    compare.clear()

    result = compare.add(SEED_IDS[0])
    check("Compare add 1", result["ok"] and compare.badge_text() == "1/3")
    show("Toast thêm", result["message"])

    table = compare.build_table(MAJOR)
    check("1 trường -> need_more", table["state"] == "need_more")
    show("Thông báo thiếu trường", table["message"])

    check("Duplicate", not compare.add(SEED_IDS[0])["ok"])
    show("Toast trùng", compare.add(SEED_IDS[0])["message"])

    compare.add(SEED_IDS[1])
    table = compare.build_table(MAJOR)
    check("2 trường -> ok", table["state"] == "ok")

    print("\n--- Bảng so sánh:", MAJOR)
    print("Cột:", [column["name"] for column in table["columns"]])

    for section in table["sections"]:
        print(section["title"])

        for row in section["rows"]:
            cells = [
                f"{cell['text']}{' ★ ' + cell['tag'] if cell['star'] and cell['tag'] else (' ★' if cell['star'] else '')}"
                for cell in row["cells"]
            ]
            print(f"  {row['label']}: {cells}")

    for metric in ("gpa", "ielts", "tuition"):
        chart = compare.build_chart_data(metric, MAJOR)
        print(f"\n--- Biểu đồ {metric}:", chart)
        print("Nhận xét:", compare.build_comment(metric, MAJOR))

    check(
        "Chart tuition: Tokyo thấp nhất",
        compare.build_chart_data("tuition", MAJOR)["best_index"] == 1,
    )

    compare.add(SEED_IDS[2])
    result = compare.add("university-of-melbourne")
    check("Đủ 3 thì không thêm được", not result["ok"])
    show("Toast đủ 3", result["message"])

    result = compare.remove(SEED_IDS[2])
    show("Toast xóa 1", result["message"])

    result = compare.clear()
    check("Clear", compare.count() == 0)
    show("Toast xóa hết", result["message"])


def _school_form():
    return {
        "name": f"P4 Test University {uuid4().hex[:6]}",
        "country": "Việt Nam",
        "location": "Hà Nội",
        "type": "Đại học Công lập",
        "qs_rank": 999,
        "website": "https://example.edu",
        "image_url": "",
        "founded": 2000,
        "students": 1000,
        "acceptance_rate": 50,
        "overview": "Trường dùng để kiểm thử.",
        "general": {
            "gpa_min": 3.0,
            "ielts_min": 6.0,
            "ielts_note": "",
            "sat_min": None,
            "sat_note": "",
            "avg_tuition": 5000,
            "deadline": "01/01",
        },
        "majors": [
            {
                "name": "Ngành thử nghiệm",
                "faculty": "",
                "gpa_min": 3.0,
                "ielts_min": 6.0,
                "ielts_note": "",
                "sat_min": None,
                "sat_note": "",
                "tuition_per_year": 5000,
            }
        ],
    }


def test_admin(created_ids):
    result = admin.list_all()
    check("Admin list_all", result["ok"] and len(result["data"]) >= 5)

    result = admin.search("không-có-trường-này-zzz")
    check("Admin search rỗng", result["ok"] and result["data"] == [])
    show("Thông báo tìm rỗng", result["message"])

    errors = admin.validate({
        "name": "", "country": "", "location": "", "overview": "",
        "website": "abc", "general": {"gpa_min": 5}, "majors": [],
    })
    print("\n--- Lỗi validate:")

    for key, text in errors.items():
        print(f"  {key}: {text}")

    check("Validate bắt đủ lỗi", {
        "name", "country", "location", "overview",
        "website", "gpa_min", "majors",
    } <= set(errors))

    form = _school_form()
    result = admin.create(form)
    check("Create", result["ok"])
    show("Toast thêm", result["message"])

    new_id = result["data"]["_id"]
    created_ids.append(new_id)

    saved = university_repo.get_by_id(new_id)
    check("Create có short/aliases", bool(saved["short"]) and saved["aliases"] == [])

    result = admin.create(form)
    check("Create trùng tên", not result["ok"] and "name" in result["errors"])
    show("Lỗi trùng tên", result["message"])

    result = admin.update(new_id, form)
    check("Update không đổi", result["ok"])
    show("Toast không đổi", result["message"])

    form["overview"] = "Mô tả đã sửa."
    result = admin.update(new_id, form)
    check("Update có đổi", result["ok"])
    show("Toast cập nhật", result["message"])
    check(
        "Update giữ required_docs",
        "required_docs" in university_repo.get_by_id(new_id)["general"],
    )

    result = admin.delete(new_id)
    check("Delete", result["ok"] and university_repo.get_by_id(new_id) is None)
    show("Toast xóa", result["message"])
    created_ids.remove(new_id)


def test_chatbot():
    show("Lời chào", chatbot.greeting()["text"])

    for item in chatbot.sample_questions():
        result = chatbot.reply(item["text"])
        show(f"[{item['kind']}] {item['text']}", result["text"])

    text = chatbot.reply("GPA 3.6, IELTS 7.0, ngành CNTT, ngân sách 40000 USD")["text"]
    check(
        "Nghiệm thu: có Melbourne và Tokyo, không có Toronto",
        "Melbourne" in text and "Tokyo" in text and "Toronto" not in text,
    )

    for question in (
        "Học phí ngành CNTT của Melbourne bao nhiêu?",
        "Hạn nộp hồ sơ của Tokyo là khi nào?",
        "",
        "a" * 600,
        "@@@ ### 😀",
    ):
        show(question[:60] or "(câu rỗng)", chatbot.reply(question)["text"])

    result = chatbot.recommend({
        "gpa": "5.0", "ielts": "10.5",
        "major": "Tất cả các ngành", "budget": "-5000",
    })
    check("Form lỗi từng ô", not result["ok"] and set(result["errors"]) == {"gpa", "ielts", "budget"})
    print("Lỗi theo ô:", result["errors"])

    result = chatbot.recommend({
        "gpa": "3.6", "ielts": "7.0", "major": MAJOR, "budget": "40000",
    })
    check("Form hợp lệ", result["ok"] and "Melbourne" in result["data"]["text"])
    show("Gợi ý từ form", result["data"]["text"])


def main():
    if MONGO_DB_NAME != "unicompare_p4":
        raise SystemExit("Chi duoc kiem thu tren unicompare_p4.")

    created_ids = []

    try:
        print(f"Database: {MONGO_DB_NAME}")

        if any(university_repo.get_by_id(uni_id) is None for uni_id in SEED_IDS):
            raise SystemExit("Chua co du lieu mau. Chay: python scripts/seed.py")

        print("\nCOMPARE SERVICE")
        test_compare()

        print("\nADMIN SERVICE")
        test_admin(created_ids)

        print("\nCHATBOT SERVICE")
        test_chatbot()

        print("\nALL TESTS PASSED")

    finally:
        try:
            for uni_id in created_ids:
                university_repo.delete(uni_id)

            compare.clear()
        finally:
            close_connection()


if __name__ == "__main__":
    main()