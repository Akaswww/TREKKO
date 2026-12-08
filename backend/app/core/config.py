"""Planned module: config. Not implemented yet."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class Settings:

    APP_NAME = "TREKKO"

    APP_VERSION = "1.0.0"

    API_PREFIX = "/api/v1"

    DATA_MODE = "synthetic"

    GPS_UPDATE_INTERVAL = 30

    OLLAMA_HOST = "http://127.0.0.1:11434"

    OLLAMA_MODEL = "qwen2.5:1.5b"

    DATABASE_PATH = (
        ROOT / "datasets/local"
    )

    ALLOWED_ORIGINS = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost",
        "https://localhost",
        "capacitor://localhost"
    ]

settings = Settings()
