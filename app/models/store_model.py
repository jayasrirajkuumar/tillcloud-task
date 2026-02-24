from datetime import datetime, timezone
from bson import ObjectId
from database import get_db


class StoreModel:
    """MongoDB model for Store documents."""

    COLLECTION = "stores"

    @staticmethod
    def collection():
        return get_db()[StoreModel.COLLECTION]

    @staticmethod
    def create(name: str, location: str, owner_email: str, password_hash: str) -> dict:
        """Insert a new store document and return it."""
        doc = {
            "name": name,
            "location": location,
            "owner_email": owner_email,
            "password_hash": password_hash,
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }
        result = StoreModel.collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    @staticmethod
    def find_by_id(store_id: str) -> dict | None:
        try:
            return StoreModel.collection().find_one({"_id": ObjectId(store_id), "is_active": True})
        except Exception:
            return None

    @staticmethod
    def find_by_email(email: str) -> dict | None:
        return StoreModel.collection().find_one({"owner_email": email})

    @staticmethod
    def find_all() -> list:
        return list(
            StoreModel.collection().find(
                {"is_active": True},
                {"password_hash": 0}  # never return password hash
            )
        )

    @staticmethod
    def serialize(store: dict) -> dict:
        """Convert MongoDB document to JSON-serializable dict."""
        return {
            "id": str(store["_id"]),
            "name": store["name"],
            "location": store.get("location", ""),
            "owner_email": store.get("owner_email", ""),
            "is_active": store.get("is_active", True),
            "created_at": store["created_at"].isoformat() if store.get("created_at") else None,
        }
