"""
Database models for the ANPR system.

Uses SQLAlchemy with a simple SQLite backend by default.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    String,
    create_engine,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from anpr_system.config import settings


engine = create_engine(settings.DB_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

Base = declarative_base()


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(32), unique=True, index=True, nullable=False)
    owner_name = Column(String(128), nullable=True)
    is_authorized = Column(Boolean, default=True)
    notes = Column(String(256), nullable=True)

    events = relationship("Event", back_populates="vehicle")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(32), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    direction = Column(String(16), nullable=True)  # "entry", "exit", or None
    camera_id = Column(String(64), nullable=True)
    status = Column(String(32), nullable=False)  # "allowed", "blocked", "unknown"
    confidence = Column(String(16), nullable=True)
    image_path = Column(String(256), nullable=True)

    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    vehicle = relationship("Vehicle", back_populates="events")


def init_db() -> None:
    """
    Create all tables if they do not exist.
    """
    Base.metadata.create_all(bind=engine)

