import unicodedata

SCHOOLS = (
    ("university-of-melbourne", "University of Melbourne", "Úc"),
    ("university-of-toronto", "University of Toronto", "Canada"),
    ("nus", "NUS Singapore", "Singapore"),
    ("university-of-tokyo", "University of Tokyo", "Nhật Bản"),
    ("eth-zurich", "ETH Zurich", "Thụy Sĩ"),
)

MELBOURNE = {
    "location": "Melbourne, Victoria, Úc",
    "type": "Đại học Công lập",
    "qs_rank": 13,
    "overview": "Trường đại học tại Melbourne với các chương trình đào tạo đa ngành. "
                "Thông tin tuyển sinh bên dưới là dữ liệu minh họa.",
    "founded": 1853,
    "students": 54000,
    "acceptance_rate": 70.0,
    "currency": "USD",
    "general": {
        "gpa_min": 3.4, "ielts_min": 6.5, "ielts_note": "Không kỹ năng dưới 6.0",
        "sat_min": 1320, "sat_note": "Khuyến nghị", "avg_tuition": 34000,
        "deadline": "31/10 (kỳ tháng 2) và 30/04 (kỳ tháng 7)",
        "required_docs": "Học bạ, chứng chỉ tiếng Anh, bài luận cá nhân và hộ chiếu.",
    },
    "majors": [
        {"name": name, "gpa_min": gpa, "ielts_min": ielts, "sat_min": sat,
         "tuition_per_year": fee}
        for name, gpa, ielts, sat, fee in (
            ("Khoa học Máy tính & CNTT", 3.5, 6.5, 1350, 35500),
            ("Thương mại & Tài chính", 3.4, 6.5, 1320, 34000),
            ("Kỹ thuật Điện tử", 3.5, 6.5, 1340, 38000),
            ("Thiết kế & Kiến trúc", 3.2, 6.5, None, 33700),
            ("Y khoa", 3.8, 7.0, 1420, 54000),
        )
    ],
}


def _normalize(text):
    value = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return "".join(char for char in value if not unicodedata.combining(char))


def quick_suggestions():
    return [{"label": name, "keyword": name} for _, name, _ in SCHOOLS] + [
        {"label": "Ngành CNTT", "keyword": "CNTT"},
    ]


def get_detail(uni_id):
    for key, name, country in SCHOOLS:
        if key == uni_id:
            school = {"uni_id": key, "name": name, "country": country}
            if key == "university-of-melbourne":
                school.update(MELBOURNE)
            return school
    return None


def list_university_options():
    return [(key, name) for key, name, _ in SCHOOLS]


def filter_majors(university, query):
    keyword = _normalize(query)
    return [
        major for major in university.get("majors", ())
        if keyword in _normalize(f"{major['name']} GPA IELTS SAT {major.get('sat_note', '')}")
    ]


def search(keyword):
    keyword = keyword.strip()
    if not keyword or not any(char.isalnum() for char in keyword):
        message = "Vui lòng nhập tên trường, quốc gia hoặc ngành học."
        return {"ok": False, "message": message, "errors": {"keyword": message}}
    normalized = _normalize(keyword)
    items = []
    for key, name, country in SCHOOLS:
        school = get_detail(key)
        if normalized in _normalize(f"{name} {country}") or filter_majors(school, keyword):
            items.append(school)
    return {"ok": True, "data": {"keyword": keyword, "count": len(items), "items": items}}
