from datetime import datetime, timezone
from bson import ObjectId
from database import get_db


class MenuItemModel:
    """MongoDB model for MenuItem documents."""

    COLLECTION = "menu_items"

    @staticmethod
    def collection():
        return get_db()[MenuItemModel.COLLECTION]

    @staticmethod
    def create(store_id: str, name: str, price: float, category: str, description: str = "") -> dict:
        """Insert a new menu item for a store."""
        doc = {
            "store_id": store_id,           # tenant key – isolates data per store
            "name": name,
            "price": round(float(price), 2),
            "category": category,
            "description": description,
            "is_available": True,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }
        result = MenuItemModel.collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    @staticmethod
    def find_by_store(store_id: str) -> list:
        """Return all available menu items for a specific store (multi-tenant isolation)."""
        return list(
            MenuItemModel.collection().find(
                {"store_id": store_id, "is_available": True}
            )
        )

    @staticmethod
    def find_by_id(item_id: str) -> dict | None:
        try:
            return MenuItemModel.collection().find_one({"_id": ObjectId(item_id)})
        except Exception:
            return None

    @staticmethod
    def find_by_store_and_id(store_id: str, item_id: str) -> dict | None:
        """Find a menu item ensuring it belongs to the given store (tenant isolation)."""
        try:
            return MenuItemModel.collection().find_one(
                {"_id": ObjectId(item_id), "store_id": store_id}
            )
        except Exception:
            return None

    @staticmethod
    def update(item_id: str, updates: dict) -> bool:
        updates["updated_at"] = datetime.now(timezone.utc)
        result = MenuItemModel.collection().update_one(
            {"_id": ObjectId(item_id)},
            {"$set": updates}
        )
        return result.modified_count > 0

    @staticmethod
    def delete(store_id: str, item_id: str) -> bool:
        """Soft delete – mark as unavailable."""
        result = MenuItemModel.collection().update_one(
            {"_id": ObjectId(item_id), "store_id": store_id},
            {"$set": {"is_available": False, "updated_at": datetime.now(timezone.utc)}}
        )
        return result.modified_count > 0

    @staticmethod
    def serialize(item: dict) -> dict:
        return {
            "id": str(item["_id"]),
            "store_id": item["store_id"],
            "name": item["name"],
            "price": item["price"],
            "category": item.get("category", ""),
            "description": item.get("description", ""),
            "is_available": item.get("is_available", True),
            "created_at": item["created_at"].isoformat() if item.get("created_at") else None,
        }
