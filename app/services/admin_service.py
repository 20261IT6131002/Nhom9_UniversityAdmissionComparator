
from app.result import ok, fail
from app.repositories import university_repo


def list_all():
    universities = university_repo.get_all()

    return ok(
        data=universities,
        toast=""
    )


def search(keyword):
    keyword = str(keyword or "").strip()

    if not keyword:
        return list_all()

    universities = university_repo.search(keyword)

    return ok(
        f"Tìm thấy {len(universities)} trường.",
        data=universities,
        toast=""
    )


def get_for_edit(uni_id):
    return university_repo.get_by_id(uni_id)


def validate(data):
    errors = {}

    if not str(data.get("name") or "").strip():
        errors["name"] = "Vui lòng nhập tên trường."

    if not str(data.get("country") or "").strip():
        errors["country"] = "Vui lòng nhập quốc gia."

    if not data.get("majors"):
        errors["majors"] = "Trường phải có ít nhất một ngành đào tạo."

    return errors


def create(data):
    return fail(
        "Chức năng thêm trường đang phát triển.",
        toast="info"
    )


def update(uni_id, data):
    return fail(
        "Chức năng cập nhật trường đang phát triển.",
        toast="info"
    )


def delete(uni_id):
    return fail(
        "Chức năng xóa trường đang phát triển.",
        toast="info"
    )
