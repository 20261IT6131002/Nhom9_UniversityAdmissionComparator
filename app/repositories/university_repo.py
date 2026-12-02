
from app.db import get_db
from app.utils import normalize, make_slug


def get_all():
    return list(
        get_db()["universities"].find().sort("name", 1)
    )


def get_by_id(uni_id):
    return get_db()["universities"].find_one({"_id": uni_id})


def get_by_ids(ids):
    if not ids:
        return []

    documents = get_db()["universities"].find(
        {"_id": {"$in": list(ids)}}
    )

    university_map = {
        item["_id"]: item
        for item in documents
    }

    return [
        university_map[uni_id]
        for uni_id in ids
        if uni_id in university_map
    ]


def search(keyword):
    keyword = normalize(keyword)

    if not keyword:
        return []

    universities = get_all()
    results = []

    for university in universities:
        fields = [
            university.get("name", ""),
            university.get("country", ""),
        ]

        fields.extend(university.get("aliases", []))

        for major in university.get("majors", []):
            fields.append(major.get("name", ""))

        if any(
            keyword in normalize(str(value or ""))
            for value in fields
        ):
            results.append(university)

    return results


def add(data):
    university = dict(data)

    if not university.get("_id"):
        university["_id"] = make_slug(
            university.get("name", "")
        )

    result = get_db()["universities"].insert_one(university)

    return str(result.inserted_id)


def update(uni_id, data):
    university = dict(data)
    university.pop("_id", None)

    if not university:
        return False

    result = get_db()["universities"].update_one(
        {"_id": uni_id},
        {"$set": university}
    )

    return result.matched_count > 0


def delete(uni_id):
    result = get_db()["universities"].delete_one(
        {"_id": uni_id}
    )

    return result.deleted_count > 0


def count():
    return get_db()["universities"].count_documents({})
