from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends

from auth import get_current_user
from db import db
from routes.auctions import auction_to_json, find_auction

router = APIRouter(tags=["Watchlist"])


@router.post("/watchlist/{auction_id}")
def add_to_watchlist(auction_id: str, user=Depends(get_current_user)):
    find_auction(auction_id)  # 404 if it does not exist
    key = {"userId": str(user["_id"]), "auctionId": auction_id}
    # upsert: creates the row only if it is not there yet, so no duplicates
    db.watchlist.update_one(key, {"$setOnInsert": {"createdAt": datetime.now(timezone.utc)}}, upsert=True)
    return {"ok": True}


@router.delete("/watchlist/{auction_id}")
def remove_from_watchlist(auction_id: str, user=Depends(get_current_user)):
    db.watchlist.delete_one({"userId": str(user["_id"]), "auctionId": auction_id})
    return {"ok": True}


@router.get("/watchlist")
def my_watchlist(user=Depends(get_current_user)):
    """The auctions I am watching (full auction documents)."""
    rows = db.watchlist.find({"userId": str(user["_id"])}).sort("createdAt", -1)
    ids = [ObjectId(row["auctionId"]) for row in rows]
    return [auction_to_json(a) for a in db.auctions.find({"_id": {"$in": ids}})]
