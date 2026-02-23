from pymongo import MongoClient
from config import Config

client = None
db = None


def init_db(app):
    """Initialize MongoDB connection and attach to app."""
    global client, db
    client = MongoClient(Config.MONGO_URI)
    db = client.get_default_database()

    # Create indexes for better query performance
    db.stores.create_index("name")
    db.menu_items.create_index([("store_id", 1), ("name", 1)])
    db.orders.create_index("store_id")

    app.db = db
    return db


def get_db():
    """Return the current database instance."""
    return db
