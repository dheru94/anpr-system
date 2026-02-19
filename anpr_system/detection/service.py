"""
Core detection service for the ANPR system.

Provides a reusable interface for:
- Loading the fine-tuned YOLOv8 number plate model
- Running inference on single images (NumPy arrays / OpenCV frames)
- Returning structured detection results
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional

import cv2
import numpy as np
from ultralytics import YOLO

from anpr_system.config import settings


@dataclass
class PlateDetection:
    plate_bbox: Tuple[float, float, float, float]  # x1, y1, x2, y2
    confidence: float
    class_id: int
    class_name: str


class ANPRDetector:
    """
    Wraps the YOLO model and exposes a simple detection interface.
    """

    def __init__(self, weights_path: Optional[str] = None, device: str = "cpu", conf: float = None) -> None:
        self.weights_path = str(weights_path or settings.NUMPLATE_WEIGHTS)
        self.device = device
        self.conf = conf if conf is not None else settings.DEFAULT_CONFIDENCE

        self.model = YOLO(self.weights_path)

    def detect(self, frame: np.ndarray) -> List[PlateDetection]:
        """
        Run plate detection on a single BGR frame (as from OpenCV).
        """
        # Ultralytics expects images in standard formats; BGR NumPy frames work.
        results = self.model(frame, device=self.device, conf=self.conf)
        detections: List[PlateDetection] = []

        if not results:
            return detections

        result = results[0]
        boxes = result.boxes
        names = result.names

        for box in boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            conf = float(box.conf[0].item())
            cls_id = int(box.cls[0].item())
            cls_name = names.get(cls_id, str(cls_id))

            detections.append(
                PlateDetection(
                    plate_bbox=(x1, y1, x2, y2),
                    confidence=conf,
                    class_id=cls_id,
                    class_name=cls_name,
                )
            )

        return detections

    @staticmethod
    def crop_plate(frame: np.ndarray, bbox: Tuple[float, float, float, float]) -> np.ndarray:
        """
        Crop a plate region from the frame, given a bounding box.
        """
        x1, y1, x2, y2 = map(int, bbox)
        h, w = frame.shape[:2]

        x1 = max(0, min(x1, w - 1))
        y1 = max(0, min(y1, h - 1))
        x2 = max(0, min(x2, w))
        y2 = max(0, min(y2, h))

        return frame[y1:y2, x1:x2].copy()


def load_image_from_bytes(data: bytes) -> np.ndarray:
    """
        Decode an image from raw bytes into an OpenCV BGR NumPy array.
    """
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode image from provided bytes.")
    return img

