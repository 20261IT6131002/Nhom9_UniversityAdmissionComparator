
from app.repositories import university_repo
from app.utils import normalize


def get_detail(uni_id):
    if not uni_id:
        return None

    return university_repo.get_by_id(uni_id)


def filter_majors(university, query):
    if not university:
        return []

    majors = university.get("majors", [])
    query = normalize(query)

    if not query:
        return majors

    results = []

    for major in majors:
        fields = [
            major.get("name", ""),
            major.get("ielts_note", ""),
            major.get("sat_note", ""),
        ]

        if major.get("ielts_min") is not None:
            fields.append(f"IELTS {major['ielts_min']}")

        if major.get("sat_min") is not None:
            fields.append(f"SAT {major['sat_min']}")

        if any(query in normalize(value) for value in fields):
            results.append(major)

    return results


def list_university_options():
    universities = university_repo.get_all()

    return [
        (university["_id"], university["name"])
        for university in universities
    ]
