"""
StoreService – Business logic for store management.
"""

import bcrypt
from app.models.store_model import StoreModel


class StoreService:

    @staticmethod
    def create_store(name: str, location: str, owner_email: str, password: str) -> dict:
        """
        Create a new store after hashing the password.
        Raises ValueError if a store with the same email already exists.
        """
        if StoreModel.find_by_email(owner_email):
            raise ValueError(f"A store with email '{owner_email}' already exists.")

        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        store = StoreModel.create(name, location, owner_email, password_hash)
        return StoreModel.serialize(store)

    @staticmethod
    def get_store(store_id: str) -> dict | None:
        store = StoreModel.find_by_id(store_id)
        return StoreModel.serialize(store) if store else None

    @staticmethod
    def get_all_stores() -> list:
        return [StoreModel.serialize(s) for s in StoreModel.find_all()]

    @staticmethod
    def verify_password(email: str, password: str) -> dict | None:
        """
        Verify login credentials.
        Returns the store document (without password_hash) on success, else None.
        """
        store = StoreModel.find_by_email(email)
        if not store:
            return None
        if bcrypt.checkpw(password.encode("utf-8"), store["password_hash"].encode("utf-8")):
            return StoreModel.serialize(store)
        return None
