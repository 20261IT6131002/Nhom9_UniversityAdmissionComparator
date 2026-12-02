
from app.result import fail
from app.repositories import university_repo


def greeting():
    return {
        "text": "Xin chào! Tôi có thể giúp bạn tìm hiểu và lựa chọn trường đại học phù hợp.",
        "context": {}
    }


def reply(message, context=None):
    return {
        "text": "Chức năng tư vấn đang phát triển.",
        "context": context or {}
    }


def recommend(profile):
    return fail(
        "Chức năng gợi ý trường đang phát triển.",
        toast="info"
    )


def majors_for_dropdown():
    universities = university_repo.get_all()

    majors = {
        major["name"]
        for university in universities
        for major in university.get("majors", [])
    }

    return ["Tất cả các ngành"] + sorted(majors)


def sample_questions():
    return [
        {
            "text": "Tôi muốn tìm trường đào tạo ngành CNTT.",
            "kind": "happy"
        },
        {
            "text": "Học phí ngành CNTT của Melbourne bao nhiêu?",
            "kind": "happy"
        },
        {
            "text": "Trường nào phù hợp với GPA 3.6 và IELTS 7.0?",
            "kind": "happy"
        },
        {
            "text": "Tôi chưa có chứng chỉ IELTS thì sao?",
            "kind": "edge"
        },
        {
            "text": "Tôi có ngân sách 500 USD mỗi năm.",
            "kind": "edge"
        }
    ]


def starter_for_school(uni_id):
    university = university_repo.get_by_id(uni_id)

    if university is None:
        return "Hãy tư vấn cho tôi về các trường đại học."

    return f"Hãy tư vấn cho tôi về {university['name']}."
