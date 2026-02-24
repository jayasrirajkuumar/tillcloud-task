"""
services/deal_service.py

Smart Deal Logic – The ONLY place where pricing deals are evaluated.

Rule:
    If an order contains ALL THREE of:
        • Large Pizza
        • Garlic Bread
        • 1.25L Drink
    → Total is automatically set to $25.00 (Combo Deal).

This class is called by OrderService. Controllers never touch deal logic.
"""

COMBO_DEAL_NAME  = "Combo Deal"
COMBO_DEAL_PRICE = 25.00

# Keywords to match (case-insensitive, partial match)
COMBO_REQUIRED = ["large pizza", "garlic bread", "1.25l drink"]


class DealService:

    @staticmethod
    def apply_combo_deal(order_items: list) -> dict:
        """
        Check if order qualifies for the Combo Deal and return pricing result.

        :param order_items: List of dicts with at least a 'name' key.
        :return: dict with keys:
                   deal_applied (bool)
                   deal_name    (str | None)
                   total        (float | None)  – None means no override
                   savings      (float)
        """
        item_names = [item["name"].lower().strip() for item in order_items]

        combo_matched = all(
            any(required in name for name in item_names)
            for required in COMBO_REQUIRED
        )

        if combo_matched:
            subtotal = sum(item.get("line_total", 0) for item in order_items)
            savings  = round(subtotal - COMBO_DEAL_PRICE, 2)
            return {
                "deal_applied": True,
                "deal_name":    COMBO_DEAL_NAME,
                "total":        COMBO_DEAL_PRICE,
                "savings":      max(savings, 0.0),
            }

        return {
            "deal_applied": False,
            "deal_name":    None,
            "total":        None,   # no override – use normal subtotal
            "savings":      0.0,
        }
