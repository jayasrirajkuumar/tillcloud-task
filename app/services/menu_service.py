"""
MenuService – Business logic for menu item management (per store).
"""

from app.models.menu_item_model import MenuItemModel
from app.models.store_model import StoreModel


class MenuService:

    @staticmethod
    def add_item(store_id: str, name: str, price: float, category: str, description: str = "") -> dict:
        """
        Add a menu item to a specific store.
        Raises ValueError if the store does not exist.
        """
        if not StoreModel.find_by_id(store_id):
            raise ValueError(f"Store with id '{store_id}' does not exist.")

        if price <= 0:
            raise ValueError("Price must be greater than 0.")

        item = MenuItemModel.create(store_id, name, price, category, description)
        return MenuItemModel.serialize(item)

    @staticmethod
    def get_menu(store_id: str) -> list:
        """
        Return all available menu items for a store.
        Raises ValueError if the store does not exist.
        """
        if not StoreModel.find_by_id(store_id):
            raise ValueError(f"Store with id '{store_id}' does not exist.")
        return [MenuItemModel.serialize(i) for i in MenuItemModel.find_by_store(store_id)]

    @staticmethod
    def update_item(store_id: str, item_id: str, updates: dict) -> dict:
        """
        Update a menu item that belongs to the given store.
        Raises ValueError if the item is not found for this store.
        """
        item = MenuItemModel.find_by_store_and_id(store_id, item_id)
        if not item:
            raise ValueError(f"Menu item '{item_id}' not found for this store.")

        allowed_fields = {"name", "price", "category", "description", "is_available"}
        filtered = {k: v for k, v in updates.items() if k in allowed_fields}

        if "price" in filtered:
            if float(filtered["price"]) <= 0:
                raise ValueError("Price must be greater than 0.")
            filtered["price"] = round(float(filtered["price"]), 2)

        MenuItemModel.update(item_id, filtered)
        updated = MenuItemModel.find_by_store_and_id(store_id, item_id)
        return MenuItemModel.serialize(updated)

    @staticmethod
    def delete_item(store_id: str, item_id: str) -> bool:
        """
        Soft-delete a menu item (marks as unavailable).
        Raises ValueError if the item is not found for this store.
        """
        item = MenuItemModel.find_by_store_and_id(store_id, item_id)
        if not item:
            raise ValueError(f"Menu item '{item_id}' not found for this store.")
        return MenuItemModel.delete(store_id, item_id)
