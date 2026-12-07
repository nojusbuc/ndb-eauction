# Fills the categories collection. Run once: python seed.py
from db import db

# Each category lists the attributes shown in the "create auction" form.
CATEGORIES = [
    {"name": "Electronics", "attributes": ["brand", "model"]},
    {"name": "Vehicles", "attributes": ["make", "model", "year", "mileage"]},
    {"name": "Fashion", "attributes": ["brand", "size"]},
    {"name": "Other", "attributes": []},
]

if __name__ == "__main__":
    db.categories.delete_many({})
    db.categories.insert_many(CATEGORIES)
    print("Inserted", db.categories.count_documents({}), "categories")
