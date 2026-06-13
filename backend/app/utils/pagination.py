from typing import TypeVar

from beanie import Document

T = TypeVar("T", bound=Document)


async def paginate_query(query, page: int, per_page: int) -> tuple[list, int]:
    skip = (page - 1) * per_page
    total = await query.count()
    items = await query.skip(skip).limit(per_page).to_list()
    return items, total


def build_meta(page: int, per_page: int, total: int) -> dict:
    return {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": max(1, (total + per_page - 1) // per_page),
        "has_next": page * per_page < total,
        "has_prev": page > 1,
    }
