from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from auth import get_current_user
from db import db
from routes.orders import find_order

router = APIRouter(tags=["Reviews"])


class ReviewBody(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = ""


@router.post("/orders/{order_id}/review")
def leave_review(order_id: str, body: ReviewBody, user=Depends(get_current_user)):
    """Buyer reviews the seller and the seller reviews the buyer, once each, after the order is completed."""
    order = find_order(order_id)
    user_id = str(user["_id"])

    if user_id not in (order["buyerId"], order["sellerId"]):
        raise HTTPException(403, "Only the buyer or the seller can review")
    if order["status"] != "completed":
        raise HTTPException(400, "You can review only after the order is completed")
    if db.reviews.find_one({"orderId": order_id, "authorId": user_id}):
        raise HTTPException(400, "You already reviewed this order")

    # The target is the other side of the order
    target_id = order["sellerId"] if user_id == order["buyerId"] else order["buyerId"]
    db.reviews.insert_one({
        "orderId": order_id,
        "authorId": user_id,
        "authorName": user["name"],
        "targetId": target_id,
        "rating": body.rating,
        "comment": body.comment,
        "createdAt": datetime.now(timezone.utc),
    })

    # Recalculate the target's rating with an aggregation and store it in the user document,
    # so showing a user's rating does not need to read all of their reviews
    stats = db.reviews.aggregate([
        {"$match": {"targetId": target_id}},
        {"$group": {"_id": None, "avg": {"$avg": "$rating"}, "count": {"$sum": 1}}},
    ]).next()
    db.users.update_one(
        {"_id": ObjectId(target_id)},
        {"$set": {"ratingAvg": round(stats["avg"], 2), "ratingCount": stats["count"]}},
    )
    return {"ok": True}


@router.get("/users/{user_id}/reviews")
def user_reviews(user_id: str):
    """A user's name, rating and the reviews written about them, newest first."""
    target = db.users.find_one({"_id": ObjectId(user_id)}) if ObjectId.is_valid(user_id) else None
    if target is None:
        raise HTTPException(404, "User not found")

    reviews = db.reviews.find({"targetId": user_id}).sort("createdAt", -1)
    return {
        "name": target["name"],
        "surname": target.get("surname", ""),
        "ratingAvg": target.get("ratingAvg", 0),
        "ratingCount": target.get("ratingCount", 0),
        "reviews": [{**rv, "_id": str(rv["_id"])} for rv in reviews],
    }
