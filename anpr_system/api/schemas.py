"""
Pydantic schemas used by the ANPR API.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional, Tuple

from pydantic import BaseModel, Field


class PlateDetectionSchema(BaseModel):
    plate_bbox: Tuple[float, float, float, float]
    confidence: float
    class_id: int
    class_name: str


class DetectResponse(BaseModel):
    plate_detections: List[PlateDetectionSchema]
    best_plate_text: Optional[str] = Field(
        default=None,
        description="If OCR is added later, this can contain the recognized plate text.",
    )


class VehicleBase(BaseModel):
    plate_number: str
    owner_name: Optional[str] = None
    is_authorized: bool = True
    notes: Optional[str] = None


class VehicleCreate(VehicleBase):
    pass


class VehicleRead(VehicleBase):
    id: int

    class Config:
        from_attributes = True


class EventRead(BaseModel):
    id: int
    plate_number: str
    timestamp: datetime
    direction: Optional[str] = None
    camera_id: Optional[str] = None
    status: str
    confidence: Optional[str] = None
    image_path: Optional[str] = None

    class Config:
        from_attributes = True

