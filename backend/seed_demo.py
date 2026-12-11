# Fills the databases with fake data for the demo, so the reports have something to show.
# Run from the backend folder (after seed.py created the categories):  python seed_demo.py
import random
from datetime import datetime, timedelta, timezone

from bson import ObjectId

from auth import hash_password
from db import ch, db, r
from images import make_image, save_image

random.seed(1)  # same fake data on every run
NOW = datetime.now(timezone.utc)

FIRST = ["Jonas", "Petras", "Ona", "Rasa", "Tomas", "Ieva", "Lukas", "Greta", "Mantas", "Egle", "Darius", "Monika"]
LAST = ["Kazlauskas", "Petrauskas", "Jankauskas", "Butkus", "Paulauskas", "Navickas", "Stankevicius", "Vasiliauskas"]
COMMENTS = ["Great seller", "Fast delivery", "As described", "Good communication", "Would buy again", "Okay"]

# Items per category (names match seed.py), so a title always fits its category and attributes
ITEMS = {
    "Electronics": [("iPhone 13", {"brand": "Apple", "model": "iPhone 13"}),
                    ("Samsung TV 55 inch", {"brand": "Samsung", "model": "QE55Q60"}),
                    ("Gaming laptop", {"brand": "Lenovo", "model": "Legion 5"}),
                    ("Canon camera", {"brand": "Canon", "model": "EOS 250D"}),
                    ("Sony headphones", {"brand": "Sony", "model": "WH-1000XM4"})],
    "Vehicles": [("BMW 320d", {"make": "BMW", "model": "320d"}),
                 ("Audi A4", {"make": "Audi", "model": "A4"}),
                 ("Toyota Corolla", {"make": "Toyota", "model": "Corolla"}),
                 ("Volkswagen Golf", {"make": "Volkswagen", "model": "Golf"})],
    "Fashion": [("Leather jacket", {"brand": "Zara"}), ("Nike sneakers", {"brand": "Nike"}),
                ("Adidas hoodie", {"brand": "Adidas"}), ("Levi's jeans", {"brand": "Levi's"})],
    "Other": [("Mountain bike", {}), ("Acoustic guitar", {}), ("Office chair", {}),
              ("Coffee machine", {}), ("Vintage watch", {})],
}
START_PRICES = {"Electronics": (50, 800), "Vehicles": (1500, 12000), "Fashion": (10, 150), "Other": (20, 400)}


def fake_item(category):
    """A random title and matching attributes for this category."""
    title, attributes = random.choice(ITEMS[category["name"]])
    attributes = dict(attributes)  # copy, the values below differ per auction
    if category["name"] == "Vehicles":
        attributes.update(year=random.choice([2008, 2012, 2016, 2020]),
                          mileage=random.choice([30000, 90000, 150000, 220000]))
    if category["name"] == "Fashion":
        attributes["size"] = random.choice(["S", "M", "L", "XL"])
    return title, attributes


# People bid more in the evening: used to make the "bids by hour" report look realistic
HOUR_WEIGHT = [0.1] * 7 + [0.3] * 3 + [0.5] * 6 + [0.8] * 3 + [1.0] * 5

events = []  # rows for ClickHouse, inserted in one batch at the end


def add_event(time, event_type, user_id="", auction_id="", category_id="", amount=0.0):
    events.append([time, event_type, user_id, auction_id, category_id, float(amount)])


def random_time(start, end):
    """Random moment between start and end, more likely in the evening hours."""
    while True:
        t = start + (end - start) * random.random()
        if random.random() < HOUR_WEIGHT[t.hour]:
            return t


def main():
    if input("This DELETES all users, auctions, images, bids, orders, reviews, watchlist and events. Type yes: ") != "yes":
        return
    categories = list(db.categories.find())
    if not categories:
        print("No categories found, run seed.py first")
        return

    # --- wipe old data (categories stay) ---
    for name in ["users", "auctions", "bids", "orders", "reviews", "watchlist", "fs.files", "fs.chunks"]:  # fs.* = GridFS images
        db[name].delete_many({})
    ch.command("TRUNCATE TABLE events")
    ch.command("TRUNCATE TABLE daily_stats")  # the materialized view's table is not emptied with events
    for pattern in ["session:*", "auction:*", "report:*"]:  # old sessions and cached data
        for key in r.scan_iter(pattern):
            r.delete(key)
    r.delete("trending")

    # --- users ---
    password_hash = hash_password("demo123")  # hash once, every demo user has the same password
    users = []
    for i in range(1, 26):
        created = NOW - timedelta(days=random.uniform(5, 30))
        user = {"_id": ObjectId(), "name": random.choice(FIRST), "surname": random.choice(LAST),
                "email": f"user{i}@demo.lt", "passwordHash": password_hash,
                "birthYear": random.randint(1960, 2005), "address": "Vilnius",
                "ratingAvg": 0, "ratingCount": 0, "createdAt": created}
        users.append(user)
        add_event(created, "user_registered", user_id=str(user["_id"]))
    db.users.insert_many(users)

    # --- auctions, bids, orders, reviews ---
    auctions, bids, orders, reviews = [], [], [], []
    for n in range(75):
        ended = n < 60  # 60 finished auctions, 15 still active
        seller = random.choice(users)
        category = random.choice(categories)
        title, attributes = fake_item(category)
        start_price = float(random.randint(*START_PRICES[category["name"]]))
        increment = random.choice([1, 5, 10]) if start_price < 1000 else random.choice([50, 100])
        if ended:
            created = NOW - timedelta(days=random.uniform(4, 30))
            end = created + timedelta(days=random.uniform(1, 3))
        else:
            created = NOW - timedelta(days=random.uniform(0.2, 2))
            end = NOW + timedelta(days=random.uniform(0.5, 5))
        window_end = end if ended else NOW  # bids can only exist up to now

        auction_id = ObjectId()
        seller_id, category_id = str(seller["_id"]), str(category["_id"])
        bidders = [u for u in users if u is not seller]

        # bids: times sorted, every bid is at least price + increment (same rule as bids.py)
        price, leader, auction_bids = start_price, None, []
        times = sorted(random_time(created, window_end) for _ in range(random.choice([0, 2, 3, 4, 5, 6, 8, 10])))
        for t in times:
            bidder = random.choice(bidders)
            price = price + increment * random.randint(1, 3)
            leader = bidder
            auction_bids.append({"auctionId": str(auction_id), "bidderId": str(bidder["_id"]),
                                 "bidderName": bidder["name"], "amount": price, "createdAt": t})
            add_event(t, "bid_placed", str(bidder["_id"]), str(auction_id), category_id, price)

        top_bids = [dict(b) for b in reversed(auction_bids)][:5]  # newest first, like bids.py does
        bids.extend(auction_bids)
        auctions.append({
            "_id": auction_id, "sellerId": seller_id, "sellerName": seller["name"] + " " + seller["surname"], "title": title, "description": "Demo auction",
            "categoryId": category_id, "attributes": attributes,
            "images": [save_image(make_image(str(auction_id)), "image/svg+xml", str(auction_id))], "startPrice": start_price, "bidIncrement": increment, "endAt": end,
            "currentPrice": price, "bidCount": len(auction_bids),
            "leaderId": str(leader["_id"]) if leader else None, "topBids": top_bids,
            "status": "ended" if ended else "active", "createdAt": created,
        })
        add_event(created, "auction_created", seller_id, str(auction_id), category_id, start_price)

        if not ended:
            continue
        # amount 0 = nobody bid, auction ended unsold
        add_event(end, "auction_ended", seller_id, str(auction_id), category_id, price if leader else 0.0)
        if leader is None:
            continue

        # the winner gets an order; part of the orders is paid or completed
        status = random.choice(["pending", "paid", "completed", "completed"])
        order_id = ObjectId()
        orders.append({"_id": order_id, "auctionId": str(auction_id), "buyerId": str(leader["_id"]),
                       "sellerId": seller_id, "title": title, "price": price, "status": status, "createdAt": end})
        if status != "pending":
            add_event(end + timedelta(hours=random.uniform(1, 12)), "order_paid", seller_id, str(auction_id), "", price)
        if status == "completed":
            for author, target, chance in [(leader, seller, 0.8), (seller, leader, 0.6)]:
                if random.random() < chance:
                    reviews.append({"orderId": str(order_id), "authorId": str(author["_id"]),
                                    "authorName": author["name"], "targetId": str(target["_id"]),
                                    "rating": random.choices([1, 2, 3, 4, 5], [1, 1, 2, 4, 6])[0],
                                    "comment": random.choice(COMMENTS),
                                    "createdAt": end + timedelta(days=random.uniform(0.1, 0.9))})

    # --- demo auction: no bids, ends in 10 minutes, so you can bid live and watch it close ---
    demo_id, demo_seller, demo_category = ObjectId(), users[0], categories[0]
    auctions.append({
        "_id": demo_id, "sellerId": str(demo_seller["_id"]),
        "sellerName": demo_seller["name"] + " " + demo_seller["surname"], "title": "DEMO: ends in 10 minutes",
        "description": "Bid on this one during the demo", "categoryId": str(demo_category["_id"]),
        "attributes": fake_item(demo_category)[1], "images": [save_image(make_image(str(demo_id)), "image/svg+xml", str(demo_id))], "startPrice": 20.0, "bidIncrement": 1.0,
        "endAt": NOW + timedelta(minutes=10), "currentPrice": 20.0, "bidCount": 0, "leaderId": None,
        "topBids": [], "status": "active", "createdAt": NOW,
    })
    add_event(NOW, "auction_created", str(demo_seller["_id"]), str(demo_id), str(demo_category["_id"]), 20.0)

    # --- watchlist: 40 different (user, active auction) pairs ---
    active = [a for a in auctions if a["status"] == "active"]
    pairs = set()
    while len(pairs) < 40:
        pairs.add((str(random.choice(users)["_id"]), str(random.choice(active)["_id"])))
    watchlist = [{"userId": u, "auctionId": a, "createdAt": NOW - timedelta(hours=random.uniform(1, 48))}
                 for u, a in pairs]

    # --- save everything ---
    db.auctions.insert_many(auctions)
    db.bids.insert_many(bids)
    db.orders.insert_many(orders)
    db.reviews.insert_many(reviews)
    db.watchlist.insert_many(watchlist)
    # trending sorted set: score = number of bids, same as place_bid builds it with ZINCRBY
    scores = {str(a["_id"]): a["bidCount"] for a in active if a["bidCount"] > 0}
    if scores:
        r.zadd("trending", scores)
    ch.insert("events", events,
              column_names=["event_time", "event_type", "user_id", "auction_id", "category_id", "amount"])

    # rating of every reviewed user, calculated the same way as in routes/reviews.py
    for s in db.reviews.aggregate([{"$group": {"_id": "$targetId", "avg": {"$avg": "$rating"}, "count": {"$sum": 1}}}]):
        db.users.update_one({"_id": ObjectId(s["_id"])},
                            {"$set": {"ratingAvg": round(s["avg"], 2), "ratingCount": s["count"]}})

    print(f"Done: {len(users)} users, {len(auctions)} auctions, {len(bids)} bids, {len(orders)} orders, "
          f"{len(reviews)} reviews, {len(watchlist)} watchlist rows, {len(events)} events")
    print("Demo logins: user1@demo.lt (seller of the DEMO auction), user2@demo.lt ... user25@demo.lt, password demo123")


if __name__ == "__main__":
    main()