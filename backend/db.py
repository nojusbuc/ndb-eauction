# Connections to all databases, shared by the whole app.
from datetime import datetime, timezone

import clickhouse_connect
import redis
from pymongo import MongoClient

# MongoDB: main database
mongo = MongoClient("mongodb://localhost:27017", tz_aware=True)
db = mongo["eauction"]

# Redis: sessions, cache, locks
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# ClickHouse: analytics events
ch = clickhouse_connect.get_client(host="localhost", port=8123, password="clickhouse")


def create_indexes():
    """MongoDB indexes (B-trees). Without them every query reads the whole collection (COLLSCAN).
    Each index matches a query in routes/. create_index does nothing if the index already exists,
    so this is safe to run on every start."""
    db.users.create_index("email", unique=True)  # login; unique also blocks two registrations at once
    db.auctions.create_index([("status", 1), ("endAt", 1)])  # auction list + closing loop
    db.auctions.create_index([("status", 1), ("categoryId", 1), ("endAt", 1)])  # list with category filter
    db.auctions.create_index([("sellerId", 1), ("createdAt", -1)])  # a seller's auctions
    db.bids.create_index([("auctionId", 1), ("createdAt", -1)])  # bid history, newest first
    db.bids.create_index("bidderId")  # auctions I bid on (/me/bids)
    db.orders.create_index("buyerId")  # my orders: the $or query uses both indexes
    db.orders.create_index("sellerId")
    db.watchlist.create_index([("userId", 1), ("auctionId", 1)], unique=True)  # one row per user + auction
    db.reviews.create_index([("orderId", 1), ("authorId", 1)], unique=True)  # one review per side
    db.reviews.create_index([("targetId", 1), ("createdAt", -1)])  # reviews about a user


def log_event(event_type, user_id="", auction_id="", category_id="", amount=0.0):
    """Save one analytics event to ClickHouse.
    Every normal insert creates a new part on disk that MergeTree merges later, so many one-row
    inserts make many tiny parts. async_insert lets ClickHouse collect the rows in memory and write
    them as one bigger part. wait_for_async_insert=0 returns right away without waiting for the write
    (losing a few events in a crash is acceptable for analytics).
    The MongoDB write has already happened when this runs, so if ClickHouse is down we only print
    the error: the bid or order is saved and the user should not get a 500 because of analytics."""
    try:
        ch.insert(
            "events",
            [[datetime.now(timezone.utc), event_type, user_id, auction_id, category_id, amount]],
            column_names=["event_time", "event_type", "user_id", "auction_id", "category_id", "amount"],
            settings={"async_insert": 1, "wait_for_async_insert": 0},
        )
    except Exception as e:
        print("could not save event to ClickHouse:", e)
