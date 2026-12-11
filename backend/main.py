import threading
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError

from db import create_indexes
from routes import auctions, bids, categories, images, orders, reports, reviews, users, watchlist
from routes.orders import close_expired_auctions

app = FastAPI(title="E-Auction API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(DuplicateKeyError)
def duplicate_key(request, exc):
    """A unique index (see create_indexes in db.py) rejected an insert, e.g. two registrations
    with the same email at the same moment. Answer 400 instead of a 500 server error."""
    return JSONResponse(status_code=400, content={"detail": "Already exists"})

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(auctions.router)
app.include_router(bids.router)
app.include_router(orders.router)
app.include_router(watchlist.router)
app.include_router(reviews.router)
app.include_router(reports.router)
app.include_router(images.router)


def closing_loop():
    """Every 5 seconds end the auctions whose time is up."""
    while True:
        try:
            close_expired_auctions()
        except Exception as e:
            print("closing error:", e)
        time.sleep(5)


@app.on_event("startup")
def startup():
    create_indexes()
    threading.Thread(target=closing_loop, daemon=True).start()
