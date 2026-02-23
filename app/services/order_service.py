"""
services/order_service.py

Orchestrates the full order pipeline:
  1. Resolve menu items (tenant-isolated)
  2. Calculate subtotal
  3. Apply deals via DealService.apply_combo_deal()
  4. Persist to DB
"""

from app.models.order_model import OrderModel
from app.models.menu_item_model import MenuItemModel
from app.services.deal_service import DealService


class OrderService:

    @staticmethod
    def build_order_items(store_id: str, requested_items: list) -> tuple[list, list]:
        """
        Resolve item names and prices from DB for the store.
        Returns (resolved_items, errors).
        """
        resolved = []
        errors   = []

        for entry in requested_items:
            item_id  = entry.get("item_id")
            quantity = int(entry.get("quantity", 1))

            if quantity < 1:
                errors.append(f"item_id={item_id}: quantity must be >= 1")
                continue

            menu_item = MenuItemModel.find_by_store_and_id(store_id, item_id)
            if not menu_item:
                errors.append(f"item_id={item_id}: not found in this store's menu")
                continue

            if not menu_item.get("is_available", True):
                errors.append(f"Item '{menu_item['name']}' is currently unavailable")
                continue

            line_total = round(menu_item["price"] * quantity, 2)
            resolved.append({
                "item_id":    str(menu_item["_id"]),
                "name":       menu_item["name"],
                "price":      menu_item["price"],
                "quantity":   quantity,
                "line_total": line_total,
            })

        return resolved, errors

    @staticmethod
    def calculate_subtotal(order_items: list) -> float:
        return round(sum(item["line_total"] for item in order_items), 2)

    @staticmethod
    def place_order(store_id: str, requested_items: list) -> dict:
        """
        Full order pipeline. Raises ValueError on validation failures.
        """
        if not requested_items:
            raise ValueError("Order must contain at least one item.")

        resolved_items, errors = OrderService.build_order_items(store_id, requested_items)

        if errors:
            raise ValueError("; ".join(errors))

        if not resolved_items:
            raise ValueError("No valid items found in the order.")

        subtotal = OrderService.calculate_subtotal(resolved_items)

        # ─── All deal logic delegated to DealService ──────────────────
        deal = DealService.apply_combo_deal(resolved_items)
        # ──────────────────────────────────────────────────────────────

        final_total = deal["total"] if deal["deal_applied"] else subtotal

        order = OrderModel.create(
            store_id    = store_id,
            items       = resolved_items,
            subtotal    = subtotal,
            total       = final_total,
            deal_applied= deal["deal_applied"],
            deal_name   = deal["deal_name"],
        )

        serialized = OrderModel.serialize(order)
        serialized["savings"] = deal["savings"]
        return serialized

    @staticmethod
    def get_store_orders(store_id: str) -> list:
        return [OrderModel.serialize(o) for o in OrderModel.find_by_store(store_id)]

    @staticmethod
    def get_order(store_id: str, order_id: str) -> dict | None:
        order = OrderModel.find_by_store_and_id(store_id, order_id)
        return OrderModel.serialize(order) if order else None
