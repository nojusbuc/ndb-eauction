import json

from fastapi import APIRouter

from db import db, r

router = APIRouter(tags=["Categories"])


@router.get("/categories")
def list_categories():
    """All categories. They rarely change, so the list is cached in Redis for 1 hour."""
    cached = r.get("categories")
    if cached:
        return json.loads(cached)

    categories = list(db.categories.find().sort("name"))
    for c in categories:
        c["_id"] = str(c["_id"])

    r.set("categories", json.dumps(categories), ex=3600)
    return categories
