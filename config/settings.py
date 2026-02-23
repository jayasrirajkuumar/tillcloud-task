import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Database
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/tillcloud_pos")

    # JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change_me_in_production")
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", 24))

    # Flask
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    PORT = int(os.getenv("PORT", 5000))
