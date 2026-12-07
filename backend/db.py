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


def log_event(event_type, user_id="", auction_id="", category_id="", amount=0.0):
    """Save one analytics event to ClickHouse."""
    ch.insert(
        "events",
        [[datetime.now(timezone.utc), event_type, user_id, auction_id, category_id, amount]],
        column_names=["event_time", "event_type", "user_id", "auction_id", "category_id", "amount"],
    )
