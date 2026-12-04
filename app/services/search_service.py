
import re

from pymongo.errors import PyMongoError

from app import messages
from app.result import ok, fail
from app.repositories import university_repo


ALLOWED_KEYWORD = re.compile(
    r"^[\w\s.,&'’()\-+/]+$",
    re.UNICODE
)


def search(keyword):
    keyword = str(keyword or "").strip()

    if not keyword:
        return fail(
            messages.SEARCH_EMPTY_KEYWORD,
            toast="warning"
        )

    if len(keyword) > 100 or not ALLOWED_KEYWORD.fullmatch(keyword):
        return fail(
            messages.SEARCH_INVALID_KEYWORD,
            errors={
                "keyword": messages.SEARCH_INVALID_KEYWORD
            },
            toast="error"
        )

    try:
        universities = university_repo.search(keyword)

        items = []

        for university in universities:
            general = university.get("general") or {}

            items.append({
                "uni_id": university.get("_id"),
                "name": university.get("name", ""),
                "short": university.get("short", ""),
                "country": university.get("country", ""),
                "location": university.get("location", ""),
                "type": university.get("type", ""),
                "qs_rank": university.get("qs_rank"),
                "avg_tuition": general.get(
                    "avg_tuition",
                    university.get("avg_tuition")
                ),
                "acceptance_rate": university.get(
                    "acceptance_rate"
                ),
                "image_url": university.get("image_url", "")
            })

        count = len(items)

        if count:
            message = messages.SEARCH_FOUND.format(
                count=count,
                keyword=keyword
            )
            toast = "success"
        else:
            message = messages.SEARCH_NO_RESULTS.format(
                keyword=keyword
            )
            toast = ""

        return ok(
            message,
            data={
                "keyword": keyword,
                "count": count,
                "items": items
            },
            toast=toast
        )

    except PyMongoError:
        return fail(
            messages.DATABASE_UNAVAILABLE,
            toast="error"
        )


def quick_suggestions():
    return [
        {
            "label": "University of Melbourne",
            "keyword": "University of Melbourne"
        },
        {
            "label": "University of Toronto",
            "keyword": "University of Toronto"
        },
        {
            "label": "National University of Singapore",
            "keyword": "NUS Singapore"
        },
        {
            "label": "University of Tokyo",
            "keyword": "University of Tokyo"
        },
        {
            "label": "ETH Zurich",
            "keyword": "ETH Zurich"
        },
        {
            "label": "Ngành CNTT",
            "keyword": "CNTT"
        }
    ]
