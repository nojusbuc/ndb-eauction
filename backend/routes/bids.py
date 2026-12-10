from datetime import datetime, timezone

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
    # Redis lock: SET NX only succeeds if the key doesn't exist yet, so only one bid per auction
    # is processed at a time. EX 5 makes the lock expire by itself if the server crashes mid-bid.
    lock_key = f"lock:auction:{auction_id}"
    if not r.set(lock_key, "1", nx=True, ex=5):
        raise HTTPException(409, "Another bid is being placed right now, try again")

    try:
        auction = find_auction(auction_id)
        if auction["status"] != "active" or auction["endAt"] <= datetime.now(timezone.utc):
            raise HTTPException(400, "Auction is not active")
        if auction["sellerId"] == str(user["_id"]):
            raise HTTPException(400, "You can't bid on your own auction")
        min_bid = auction["currentPrice"] + auction["bidIncrement"]
        if body.amount < min_bid:
            raise HTTPException(400, f"Bid must be at least {min_bid}")

        bid = {
            "auctionId": auction_id,
            "bidderId": str(user["_id"]),
            "bidderName": user["name"],
            "amount": body.amount,
            "createdAt": datetime.now(timezone.utc),
        }
        db.bids.insert_one(bid)  # full bid history

        db.auctions.update_one({"_id": auction["_id"]}, {
            "$set": {"currentPrice": body.amount, "leaderId": bid["bidderId"]},
            "$inc": {"bidCount": 1},
            # Embedded copy of the newest bids: $position 0 adds it to the front, $slice keeps only 5
            "$push": {"topBids": {
                "$each": [{"bidderId": bid["bidderId"], "bidderName": bid["bidderName"],
                           "amount": bid["amount"], "createdAt": bid["createdAt"]}],
                "$position": 0,
                "$slice": 5,
            }},
        })
        r.delete(f"auction:{auction_id}")  # the cached auction is now outdated
        # Redis sorted set: auction id -> number of bids. ZINCRBY adds 1 to the score
        # and Redis keeps the set ordered by score, so the top auctions are one ZREVRANGE away.
        r.zincrby("trending", 1, auction_id)
    finally:
        r.delete(lock_key)

    log_event("bid_placed", user_id=bid["bidderId"], auction_id=auction_id,
              category_id=auction["categoryId"], amount=body.amount)
    return {"ok": True, "currentPrice": body.amount}


@router.get("/me/bids")
def my_bid_auctions(user=Depends(get_current_user)):
    """Ids of the auctions I have bid on (the frontend highlights them in the list)."""
    return db.bids.distinct("auctionId", {"bidderId": str(user["_id"])})


@router.get("/auctions/{auction_id}/bids")
def list_bids(auction_id: str):
    """Full bid history of an auction, newest first."""
    bids = list(db.bids.find({"auctionId": auction_id}).sort("createdAt", -1))
    for b in bids:
        b["_id"] = str(b["_id"])
    return bids
