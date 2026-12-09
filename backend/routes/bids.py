from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth import get_current_user
from db import db, log_event, r
from routes.auctions import find_auction

router = APIRouter(tags=["Bids"])


class BidBody(BaseModel):
    amount: float


@router.post("/auctions/{auction_id}/bids")
def place_bid(auction_id: str, body: BidBody, user=Depends(get_current_user)):
    user_id = str(user["_id"])

    # Redis lock: only one bid per auction is processed at a time,
    # so two simultaneous bids can't both read the same price and both win.
    lock = r.lock(f"lock:auction:{auction_id}", timeout=5)
    if not lock.acquire(blocking_timeout=3):
        raise HTTPException(409, "Auction is busy, try again")
    try:
        # Load the auction INSIDE the lock, so the price is up to date
        auction = find_auction(auction_id)
        now = datetime.now(timezone.utc)

        if auction["status"] != "active" or auction["endAt"] <= now:
            raise HTTPException(400, "Auction is not active")
        if auction["sellerId"] == user_id:
            raise HTTPException(400, "You cannot bid on your own auction")

        # First bid may equal the start price, later bids must beat the price by the increment
        if auction["bidCount"] == 0:
            minimum = auction["startPrice"]
        else:
            minimum = auction["currentPrice"] + auction["bidIncrement"]
        if body.amount < minimum:
            raise HTTPException(400, f"Bid must be at least {minimum}")

        bid = {"auctionId": auction_id, "bidderId": user_id, "amount": body.amount, "createdAt": now}
        db.bids.insert_one(dict(bid))  # copy, because insert_one adds _id to the dict

        changes = {
            "$set": {"currentPrice": body.amount, "leaderId": user_id},
            "$inc": {"bidCount": 1},
            # topBids keeps only the last 5 bids inside the auction ($slice: -5)
            "$push": {"topBids": {"$each": [bid], "$slice": -5}},
        }
        # Anti-sniping: a bid in the last 2 minutes extends the auction by 2 minutes
        if auction["endAt"] - now < timedelta(minutes=2):
            changes["$set"]["endAt"] = auction["endAt"] + timedelta(minutes=2)
        db.auctions.update_one({"_id": auction["_id"]}, changes)

        r.delete(f"auction:{auction_id}")  # cached copy is outdated now
    finally:
        lock.release()

    log_event("bid_placed", user_id=user_id, auction_id=auction_id,
              category_id=auction["categoryId"], amount=body.amount)
    return {"ok": True, "currentPrice": body.amount}


@router.get("/auctions/{auction_id}/bids")
def list_bids(auction_id: str):
    """Full bid history, highest first."""
    bids = db.bids.find({"auctionId": auction_id}).sort("amount", -1).limit(50)
    return [{**b, "_id": str(b["_id"])} for b in bids]