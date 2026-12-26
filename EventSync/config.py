
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql://", 1
    )


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "eventsync-development-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = DATABASE_URL or (
        f"sqlite:///{(BASE_DIR / 'eventsync.db').as_posix()}"
    )

    SQLALCHEMY_ENGINE_OPTIONS = (
        {
            "connect_args": {
                "options": "-csearch_path=eventsync"
            }
        }
        if DATABASE_URL and DATABASE_URL.startswith("postgresql://")
        else {}
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True

    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
