import json
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import AwareDatetime, BaseModel

from auth import get_current_user
from db import db, log_event, r
from images import make_image, save_image

router = APIRouter(tags=["Auctions"])


class AuctionBody(BaseModel):
    title: str
    description: str = ""
    categoryId: str
    attributes: dict = {}  # free-form, e.g. {"brand": "Apple", "storage": "128GB"}
    startPrice: float
    bidIncrement: float = 1.0
    endAt: AwareDatetime  # e.g. "2026-12-31T18:00:00Z"


class AuctionUpdateBody(BaseModel):
    title: str | None = None
    description: str | None = None
    attributes: dict | None = None
    startPrice: float | None = None
    bidIncrement: float | None = None


def auction_to_json(auction):
    auction["_id"] = str(auction["_id"])
    return auction


def find_auction(auction_id):
    """Load an auction from MongoDB or respond with 404."""
    auction = db.auctions.find_one({"_id": ObjectId(auction_id)}) if ObjectId.is_valid(auction_id) else None
    if auction is None:
        raise HTTPException(404, "Auction not found")
    return auction


@router.post("/auctions")
def create_auction(body: AuctionBody, user=Depends(get_current_user)):
    if not ObjectId.is_valid(body.categoryId) or not db.categories.find_one({"_id": ObjectId(body.categoryId)}):
        raise HTTPException(400, "Category not found")
    if body.startPrice <= 0 or body.bidIncrement <= 0:
        raise HTTPException(400, "Prices must be positive")
    if body.endAt <= datetime.now(timezone.utc):
        raise HTTPException(400, "End time must be in the future")

    auction = body.model_dump()
    # The id is made here (not by insert_one) because the generated picture is based on it
    auction_id = ObjectId()
    auction.update({
        "_id": auction_id,
        "images": [save_image(make_image(str(auction_id)), "image/svg+xml", str(auction_id))],  # GridFS ids
        "sellerId": str(user["_id"]),
        "sellerName": user["name"] + " " + user["surname"],  # copied, so the list needs no extra query
        "currentPrice": body.startPrice,
        "bidCount": 0,
        "leaderId": None,
        "topBids": [],  # last 5 bids, filled in when bidding is added
        "status": "active",
        "createdAt": datetime.now(timezone.utc),
    })
    db.auctions.insert_one(auction)
    log_event("auction_created", user_id=auction["sellerId"], auction_id=str(auction_id),
              category_id=body.categoryId, amount=body.startPrice)
    return auction_to_json(auction)


@router.get("/auctions")
def list_auctions(categoryId: str | None = None):
    """Active auctions, ending soonest first. Optional filter by category."""
    query = {"status": "active"}
    if categoryId:
        query["categoryId"] = categoryId
    return [auction_to_json(a) for a in db.auctions.find(query).sort("endAt", 1).limit(100)]


# Must be declared before /auctions/{auction_id}, otherwise "trending" would be read as an auction id
@router.get("/auctions/trending")
def trending_auctions():
    """Top 10 active auctions by number of bids, read from the Redis sorted set "trending"."""
    ids = r.zrevrange("trending", 0, 9)  # highest score first
    found = {str(a["_id"]): a for a in db.auctions.find({"_id": {"$in": [ObjectId(i) for i in ids]}, "status": "active"})}
    # $in returns documents in any order, so put them back in the Redis order
    return [auction_to_json(found[i]) for i in ids if i in found]


@router.get("/auctions/{auction_id}")
def get_auction(auction_id: str):
    """The auction page polls this every few seconds, so it is cached in Redis for 30 s.
    Any change to the auction deletes the cached copy."""
    cached = r.get(f"auction:{auction_id}")
    if cached:
        return json.loads(cached)

    # jsonable_encoder turns dates into ISO strings, the same format FastAPI returns without the cache
    auction = jsonable_encoder(auction_to_json(find_auction(auction_id)))
    r.set(f"auction:{auction_id}", json.dumps(auction), ex=30)
    return auction


@router.put("/auctions/{auction_id}")
def update_auction(auction_id: str, body: AuctionUpdateBody, user=Depends(get_current_user)):
    auction = find_auction(auction_id)
    if auction["sellerId"] != str(user["_id"]):
        raise HTTPException(403, "Only the seller can edit this auction")
    if auction["bidCount"] > 0 or auction["status"] != "active":
        raise HTTPException(400, "Auction can only be edited while active and before the first bid")

    changes = body.model_dump(exclude_none=True)  # only the fields that were sent
    if "startPrice" in changes:
        changes["currentPrice"] = changes["startPrice"]
    db.auctions.update_one({"_id": auction["_id"]}, {"$set": changes})
    r.delete(f"auction:{auction_id}")
    return auction_to_json(find_auction(auction_id))


@router.delete("/auctions/{auction_id}")
def cancel_auction(auction_id: str, user=Depends(get_current_user)):
    """Cancelling keeps the document but sets status to 'cancelled'."""
    auction = find_auction(auction_id)
    if auction["sellerId"] != str(user["_id"]):
        raise HTTPException(403, "Only the seller can cancel this auction")
    if auction["bidCount"] > 0 or auction["status"] != "active":
        raise HTTPException(400, "Auction can only be cancelled while active and before the first bid")

    db.auctions.update_one({"_id": auction["_id"]}, {"$set": {"status": "cancelled"}})
    r.delete(f"auction:{auction_id}")
    return {"ok": True}


@router.get("/users/{user_id}/auctions")
def user_auctions(user_id: str):
    """All auctions of one seller, newest first."""
    return [auction_to_json(a) for a in db.auctions.find({"sellerId": user_id}).sort("createdAt", -1)]
