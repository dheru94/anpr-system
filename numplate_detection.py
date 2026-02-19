"""
Thin wrapper to run the real-time ANPR demo from the structured package.

This keeps the old entrypoint name (`numplate_detection.py`) for convenience
while the actual implementation lives in `anpr_system.detection.realtime_demo`.
"""

from anpr_system.detection.realtime_demo import main


if __name__ == "__main__":
    main()

from ultralytics import YOLO
import cv2
import torch
import argparse
from pathlib import Path


def get_device(preferred: str | None = None) -> str:
    """
    Returns a valid device string for Ultralytics / Torch.
    """
    if preferred is not None:
        # Let the user explicitly force a device (e.g. "cpu", "cuda:0").
        return preferred
    return "cuda" if torch.cuda.is_available() else "cpu"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Real-time number plate detection using a fine-tuned YOLOv8 model."
    )
    parser.add_argument(
        "--weights",
        type=str,
        default="runs/number_plate/yolov8n_numplate/weights/best.pt",
        help="Path to the trained YOLOv8 weights file.",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help='Device to run inference on, e.g. "cuda", "cuda:0", or "cpu". '
             "Defaults to CUDA if available, else CPU.",
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Index of the webcam to use (0 is usually the default camera).",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.5,
        help="Confidence threshold for detections.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="If set, show the annotated frames in a window.",
    )
    parser.add_argument(
        "--save-video",
        type=str,
        default=None,
        help="Optional path to save an output video with detections (e.g. 'outputs/numplate_out.mp4').",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    weights_path = Path(args.weights)
    if not weights_path.is_file():
        raise FileNotFoundError(
            f"Weights file not found at '{weights_path}'. "
            "Make sure training has completed and the path is correct."
        )

    device = get_device(args.device)
    print(f"Using device: {device}")
    print(f"Loading model from: {weights_path}")

    model = YOLO(str(weights_path))

    # Open webcam
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open camera index {args.camera}. "
            "Check that a webcam is connected and not in use by another application."
        )

    # Optional video writer
    writer = None
    if args.save_video is not None:
        output_path = Path(args.save_video)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        print(f"Saving annotated video to: {output_path}")

    print("Starting number plate detection. Press ESC to exit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to read frame from camera. Exiting.")
                break

            # Run YOLO inference on the current frame.
            results = model(frame, device=device, conf=args.conf)

            # Draw detections on the frame.
            annotated_frame = results[0].plot()

            if args.show:
                cv2.imshow("Number Plate Detection", annotated_frame)

            if writer is not None:
                writer.write(annotated_frame)

            # ESC key to quit
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        cv2.destroyAllWindows()
        print("Detection stopped. Resources released.")


if __name__ == "__main__":
    main()
