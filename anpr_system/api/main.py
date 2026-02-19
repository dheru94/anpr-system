"""
FastAPI application exposing ANPR functionality.

Features:
- /health        : basic health check
- /detect_image  : run number plate detection on an uploaded image
- /vehicles      : CRUD for authorized vehicles
- /events/recent : list recent detection events
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import List

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from anpr_system.api.models import SessionLocal, Vehicle, Event, init_db
from anpr_system.api.schemas import (
    DetectResponse,
    PlateDetectionSchema,
    VehicleCreate,
    VehicleRead,
    EventRead,
)
from anpr_system.config import settings
from anpr_system.detection.service import ANPRDetector, load_image_from_bytes


app = FastAPI(title="ANPR System API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Initialize DB on startup
@app.on_event("startup")
def on_startup() -> None:
    init_db()


detector = ANPRDetector(device="cpu", conf=settings.DEFAULT_CONFIDENCE)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@app.post("/detect_image", response_model=DetectResponse)
async def detect_image(
    file: UploadFile = File(...),
) -> DetectResponse:
    """
    Run number plate detection on a single uploaded image.
    """
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    data = await file.read()
    frame = load_image_from_bytes(data)

    detections = detector.detect(frame)

    detection_schemas = [
        PlateDetectionSchema(
            plate_bbox=d.plate_bbox,
            confidence=d.confidence,
            class_id=d.class_id,
            class_name=d.class_name,
        )
        for d in detections
    ]

    # OCR could be added here to set best_plate_text
    return DetectResponse(plate_detections=detection_schemas, best_plate_text=None)


@app.post("/vehicles", response_model=VehicleRead)
def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)) -> VehicleRead:
    existing = db.query(Vehicle).filter(Vehicle.plate_number == vehicle.plate_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Vehicle with this plate already exists.")

    db_obj = Vehicle(
        plate_number=vehicle.plate_number,
        owner_name=vehicle.owner_name,
        is_authorized=vehicle.is_authorized,
        notes=vehicle.notes,
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


@app.get("/vehicles", response_model=List[VehicleRead])
def list_vehicles(db: Session = Depends(get_db)) -> List[VehicleRead]:
    vehicles = db.query(Vehicle).order_by(Vehicle.plate_number).all()
    return vehicles


@app.get("/events/recent", response_model=List[EventRead])
def recent_events(
    minutes: int = 60,
    db: Session = Depends(get_db),
) -> List[EventRead]:
    """
    Return detection events from the last `minutes` minutes (default: 60).
    """
    since = datetime.utcnow() - timedelta(minutes=minutes)

    events = (
        db.query(Event)
        .filter(Event.timestamp >= since)
        .order_by(Event.timestamp.desc())
        .limit(200)
        .all()
    )
    return events


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("anpr_system.api.main:app", host="0.0.0.0", port=8000, reload=True)

