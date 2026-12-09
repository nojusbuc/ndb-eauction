from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import auctions, bids, categories, users

app = FastAPI(title="E-Auction API")

# Allow the frontend (opened from another port) to call the API
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(auctions.router)
app.include_router(bids.router)
