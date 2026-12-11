from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from db import db, log_event, r

router = APIRouter(tags=["Orders"])


def close_expired_auctions():
    """Called by a background loop (see main.py). Ends auctions whose time is up
    and creates an order for the highest bidder."""
    now = datetime.now(timezone.utc)
    for auction in db.auctions.find({"status": "active", "endAt": {"$lt": now}}):
        auction_id = str(auction["_id"])
        # The filter also checks status = "active". One update on one document is atomic in MongoDB,
        # so if two backend processes close the same auction, only one of them changes it
        # and only that one creates the order.
        result = db.auctions.update_one({"_id": auction["_id"], "status": "active"}, {"$set": {"status": "ended"}})
        if result.modified_count == 0:
            continue  # already closed by someone else
        r.delete(f"auction:{auction_id}")  # cached copy still says "active"
        r.zrem("trending", auction_id)  # ended auctions leave the trending list

        if auction["leaderId"]:  # someone bid, so there is a winner
            db.orders.insert_one({
                "auctionId": auction_id,
                "buyerId": auction["leaderId"],
                "sellerId": auction["sellerId"],
                "title": auction["title"],  # copied, so the order stays the same if the auction changes
                "price": auction["currentPrice"],
                "status": "pending",
                "createdAt": now,
            })
        # amount = 0 when nobody bid (auction ended unsold)
        log_event("auction_ended", user_id=auction["sellerId"], auction_id=auction_id,
                  category_id=auction["categoryId"],
                  amount=auction["currentPrice"] if auction["leaderId"] else 0.0)


def order_to_json(order):
    order["_id"] = str(order["_id"])
    return order


def find_order(order_id):
    order = db.orders.find_one({"_id": ObjectId(order_id)}) if ObjectId.is_valid(order_id) else None
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


@router.get("/orders")
def my_orders(user=Depends(get_current_user)):
    """Orders where I am the buyer or the seller, newest first."""
    user_id = str(user["_id"])
    query = {"$or": [{"buyerId": user_id}, {"sellerId": user_id}]}
    orders = [order_to_json(o) for o in db.orders.find(query).sort("createdAt", -1)]
    # Which of these orders did I already review? One query, uses the (orderId, authorId) index
    reviewed = db.reviews.distinct("orderId", {"orderId": {"$in": [o["_id"] for o in orders]}, "authorId": user_id})
    for o in orders:
        o["reviewed"] = o["_id"] in reviewed  # the frontend hides the Review button
    return orders


@router.post("/orders/{order_id}/pay")
def pay_order(order_id: str, user=Depends(get_current_user)):
    """No real payment, the button only changes the status."""
    order = find_order(order_id)
    if order["buyerId"] != str(user["_id"]):
        raise HTTPException(403, "Only the buyer can pay")
    if order["status"] != "pending":
        raise HTTPException(400, "Order is not waiting for payment")

    db.orders.update_one({"_id": order["_id"]}, {"$set": {"status": "paid"}})
    # user_id is the SELLER here, so the "top sellers" report can sum amount per user
    log_event("order_paid", user_id=order["sellerId"], auction_id=order["auctionId"], amount=order["price"])
    return {"ok": True}


@router.post("/orders/{order_id}/complete")
def complete_order(order_id: str, user=Depends(get_current_user)):
    """Buyer confirms that the item was received."""
    order = find_order(order_id)
    if order["buyerId"] != str(user["_id"]):
        raise HTTPException(403, "Only the buyer can complete")
    if order["status"] != "paid":
        raise HTTPException(400, "Order must be paid first")

    db.orders.update_one({"_id": order["_id"]}, {"$set": {"status": "completed"}})
    return {"ok": True}
