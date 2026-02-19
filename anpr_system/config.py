"""
Configuration for the ANPR system.

Centralizes paths and simple settings so they can be imported by both
the training and detection / API modules.
"""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings:
    # Path to the fine-tuned YOLOv8 weights used for number plate detection.
    NUMPLATE_WEIGHTS: Path = PROJECT_ROOT / "runs" / "number_plate" / "yolov8n_numplate" / "weights" / "best.pt"

    # Default SQLite database for events and vehicle registry.
    DB_URL: str = f"sqlite:///{(PROJECT_ROOT / 'anpr_data.db').as_posix()}"

    # Confidence threshold used by API detection endpoint (can be overridden per-call).
    DEFAULT_CONFIDENCE: float = 0.5


settings = Settings()

