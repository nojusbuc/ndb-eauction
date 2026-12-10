import json

from fastapi import APIRouter

from db import ch, db, r

router = APIRouter(tags=["Reports"])


def run(sql):
    """Run a ClickHouse query and return rows as a list of dicts."""
    result = ch.query(sql)
    return [dict(zip(result.column_names, row)) for row in result.result_rows]


def cached(name, compute):
    """Reports are heavy (they scan the whole events table), so the result is kept in Redis for 5 minutes."""
    key = f"report:{name}"
    hit = r.get(key)
    if hit:
        return json.loads(hit)
    data = compute()
    r.set(key, json.dumps(data, default=str), ex=300)
    return data


def category_names():
    return {str(c["_id"]): c["name"] for c in db.categories.find()}


def user_names():
    return {str(u["_id"]): u["name"] + " " + u.get("surname", "") for u in db.users.find()}


@router.get("/reports/daily")
def daily():
    """New users and new auctions per day, read from daily_stats (filled by a materialized view, see init.sql)."""
    def compute():
        # sum() is still needed: SummingMergeTree adds rows of the same day together only when it
        # merges parts in the background, so a day can still be split over several rows
        return run("""
            SELECT day, sum(new_users) AS new_users, sum(new_auctions) AS new_auctions
            FROM daily_stats
            GROUP BY day ORDER BY day
        """)
    return cached("daily", compute)


@router.get("/reports/categories")
def by_category():
    """Number of bids and sales value per category (sold = auction ended with a winner)."""
    def compute():
        names = category_names()
        rows = run("""
            SELECT category_id,
                   countIf(event_type = 'bid_placed') AS bids,
                   sumIf(amount, event_type = 'auction_ended' AND amount > 0) AS sales_value
            FROM events
            WHERE category_id != ''
            GROUP BY category_id ORDER BY sales_value DESC
        """)
        return [{"category": names.get(x["category_id"], x["category_id"]),
                 "bids": x["bids"], "sales_value": x["sales_value"]} for x in rows]
    return cached("categories", compute)


@router.get("/reports/bids-by-hour")
def bids_by_hour():
    """When do people bid? Number of bids per hour of the day."""
    def compute():
        return run("""
            SELECT toHour(event_time) AS hour, count() AS bids
            FROM events
            WHERE event_type = 'bid_placed'
            GROUP BY hour ORDER BY hour
        """)
    return cached("bids-by-hour", compute)


@router.get("/reports/top-sellers")
def top_sellers():
    """Top 10 sellers by value of paid orders (user_id of an order_paid event is the seller)."""
    def compute():
        names = user_names()
        rows = run("""
            SELECT user_id, count() AS orders, sum(amount) AS sales_value
            FROM events
            WHERE event_type = 'order_paid'
            GROUP BY user_id ORDER BY sales_value DESC LIMIT 10
        """)
        return [{"seller": names.get(x["user_id"], x["user_id"]),
                 "orders": x["orders"], "sales_value": x["sales_value"]} for x in rows]
    return cached("top-sellers", compute)


@router.get("/reports/prices")
def prices():
    """Average start price vs average final price per category (only auctions that were sold)."""
    def compute():
        names = category_names()
        # inner query: one row per auction (start price from auction_created, final price from auction_ended)
        rows = run("""
            SELECT category_id, count() AS sold_auctions,
                   avg(start_price) AS avg_start_price, avg(final_price) AS avg_final_price
            FROM (
                SELECT auction_id, any(category_id) AS category_id,
                       sumIf(amount, event_type = 'auction_created') AS start_price,
                       sumIf(amount, event_type = 'auction_ended') AS final_price
                FROM events
                WHERE event_type IN ('auction_created', 'auction_ended')
                GROUP BY auction_id
                HAVING final_price > 0
            )
            GROUP BY category_id
        """)
        return [{"category": names.get(x["category_id"], x["category_id"]),
                 "sold_auctions": x["sold_auctions"],
                 "avg_start_price": round(x["avg_start_price"], 2),
                 "avg_final_price": round(x["avg_final_price"], 2)} for x in rows]
    return cached("prices", compute)