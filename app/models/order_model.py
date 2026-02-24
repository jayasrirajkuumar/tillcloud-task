from datetime import datetime, timezone
from bson import ObjectId
from database import get_db


class OrderModel:
    """MongoDB model for Order documents."""

    COLLECTION = "orders"

    @staticmethod
    def collection():
        return get_db()[OrderModel.COLLECTION]

    @staticmethod
    def create(store_id: str, items: list, subtotal: float, total: float, deal_applied: bool, deal_name: str | None) -> dict:
        """
        Insert a new order.

        :param items:       List of {item_id, name, price, quantity}
        :param subtotal:    Calculated price before deal
        :param total:       Final price (after deal if applied)
        :param deal_applied: Whether the smart combo deal was triggered
        :param deal_name:   Name of the deal applied, if any
        """
        doc = {
            "store_id": store_id,
            "items": items,
            "subtotal": round(subtotal, 2),
            "total": round(total, 2),
            "deal_applied": deal_applied,
            "deal_name": deal_name,
            "status": "placed",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }
        result = OrderModel.collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    @staticmethod
    def find_by_store(store_id: str) -> list:
        """Return all orders for a store (multi-tenant isolation via store_id)."""
        return list(
            OrderModel.collection().find({"store_id": store_id}).sort("created_at", -1)
        )

    @staticmethod
    def find_by_store_and_id(store_id: str, order_id: str) -> dict | None:
        try:
            return OrderModel.collection().find_one(
                {"_id": ObjectId(order_id), "store_id": store_id}
            )
        except Exception:
            return None

    @staticmethod
    def serialize(order: dict) -> dict:
        return {
            "id": str(order["_id"]),
            "store_id": order["store_id"],
            "items": order["items"],
            "subtotal": order["subtotal"],
            "total": order["total"],
            "deal_applied": order.get("deal_applied", False),
            "deal_name": order.get("deal_name"),
            "status": order.get("status", "placed"),
            "created_at": order["created_at"].isoformat() if order.get("created_at") else None,
        }
