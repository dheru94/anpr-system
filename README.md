# 🚗 ANPR System - Automatic Number Plate Recognition

A production-ready **Automatic Number Plate Recognition (ANPR)** system built with fine-tuned YOLOv8, featuring real-time detection, REST API, and database integration. This project demonstrates end-to-end ML system development from model fine-tuning to deployment-ready services.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-Latest-orange.svg)](https://pytorch.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-red.svg)](https://github.com/ultralytics/ultralytics)

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Technologies Used](#-technologies-used)
- [Future Enhancements](#-future-enhancements)

---

## ✨ Features

### Core Capabilities
- ✅ **Fine-tuned YOLOv8 Model** - Custom-trained on number plate dataset
- ✅ **Real-time Detection** - Live webcam-based number plate detection
- ✅ **REST API** - FastAPI backend with multiple endpoints
- ✅ **Database Integration** - SQLAlchemy ORM with SQLite (easily switchable to PostgreSQL)
- ✅ **Vehicle Management** - Whitelist/blacklist system for authorized vehicles
- ✅ **Event Logging** - Track detection events with timestamps and metadata

### Technical Highlights
- 🎯 **Modular Architecture** - Clean separation of concerns (detection, training, API)
- 🔧 **Configuration Management** - Centralized settings via `config.py`
- 📊 **Type Safety** - Full type hints and Pydantic schemas
- 🚀 **Production-Ready** - Error handling, logging, and scalable design
- 📝 **Well-Documented** - Comprehensive docstrings and API documentation

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ANPR System Architecture                  │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Training   │      │  Detection   │      │     API      │
│   Module     │─────▶│   Service    │◀─────│   Backend    │
│              │      │              │      │              │
│ train_numplate│      │ ANPRDetector │      │  FastAPI     │
│              │      │              │      │  Endpoints   │
└──────────────┘      └──────────────┘      └──────────────┘
                              │                     │
                              │                     │
                              ▼                     ▼
                    ┌─────────────────────────────────────┐
                    │      SQLite Database                │
                    │  (Vehicles, Events Tables)         │
                    └─────────────────────────────────────┘
```

**Data Flow:**
1. **Training**: Fine-tune YOLOv8 → Save weights to `runs/number_plate/`
2. **Detection**: Load weights → Process frames → Return detections
3. **API**: Accept images → Run detection → Store events in database
4. **Real-time Demo**: Webcam → Detection → Visual output

---

## 📁 Project Structure

```
object_detection/
│
├── anpr_system/                    # Main package
│   ├── __init__.py                 # Package initialization
│   ├── config.py                   # Centralized configuration
│   │
│   ├── detection/                  # Detection module
│   │   ├── __init__.py
│   │   ├── service.py              # Core ANPR detection service
│   │   └── realtime_demo.py        # Real-time webcam CLI tool
│   │
│   ├── training/                   # Training module
│   │   ├── __init__.py
│   │   └── train_numplate.py      # YOLOv8 fine-tuning script
│   │
│   └── api/                        # API backend
│       ├── __init__.py
│       ├── models.py               # SQLAlchemy database models
│       ├── schemas.py              # Pydantic request/response schemas
│       └── main.py                 # FastAPI application
│
├── runs/                           # YOLO training outputs
│   └── number_plate/
│       └── yolov8n_numplate/
│           └── weights/
│               └── best.pt        # Fine-tuned model weights
│
├── archive/                        # Dataset and artifacts
│   └── dataset.yaml                # YOLO dataset configuration
│
├── numplate_detection.py           # Convenience wrapper (runs realtime demo)
├── requirements.txt                # Python dependencies
├── README.md                        # This file
└── .gitignore                      # Git ignore rules
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- CUDA-capable GPU (optional, for faster inference)
- Webcam (for real-time demo)

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd object_detection
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Model Weights

Ensure your fine-tuned model weights exist at:
```
runs/number_plate/yolov8n_numplate/weights/best.pt
```

If you need to train the model first:
```bash
python -m anpr_system.training.train_numplate
```

---

## 💻 Usage

### Real-Time Detection Demo

Run the webcam-based detection:

```bash
python numplate_detection.py --show
```

**Options:**
- `--weights PATH` - Custom model weights path (default: `runs/number_plate/yolov8n_numplate/weights/best.pt`)
- `--device DEVICE` - Device to use: `cpu`, `cuda`, or `cuda:0` (default: auto-detect)
- `--camera INDEX` - Camera index (default: 0)
- `--conf THRESHOLD` - Confidence threshold 0.0-1.0 (default: 0.5)
- `--save-video PATH` - Save annotated video to file
- `--show` - Display detection window (required for visual output)

**Example:**
```bash
python numplate_detection.py --show --device cuda --conf 0.6
```

### Start the API Server

```bash
uvicorn anpr_system.api.main:app --reload
```

The API will be available at:
- **API Base**: `http://127.0.0.1:8000`
- **Interactive Docs**: `http://127.0.0.1:8000/docs` (Swagger UI)
- **Alternative Docs**: `http://127.0.0.1:8000/redoc` (ReDoc)

---

## 📡 API Documentation

### Endpoints

#### 1. Health Check
```http
GET /health
```
Returns API status and timestamp.

**Response:**
```json
{
  "status": "ok",
  "time": "2026-02-18T00:00:00.000000"
}
```

#### 2. Detect Number Plates
```http
POST /detect_image
Content-Type: multipart/form-data
```
Upload an image file to detect number plates.

**Request:**
- `file`: Image file (JPEG, PNG, etc.)

**Response:**
```json
{
  "plate_detections": [
    {
      "plate_bbox": [100.5, 200.3, 300.7, 250.9],
      "confidence": 0.95,
      "class_id": 0,
      "class_name": "number_plate"
    }
  ],
  "best_plate_text": null
}
```

#### 3. Create Authorized Vehicle
```http
POST /vehicles
Content-Type: application/json
```
Add a vehicle to the authorized whitelist.

**Request Body:**
```json
{
  "plate_number": "ABC1234",
  "owner_name": "John Doe",
  "is_authorized": true,
  "notes": "Company vehicle"
}
```

#### 4. List All Vehicles
```http
GET /vehicles
```
Retrieve all registered vehicles.

**Response:**
```json
[
  {
    "id": 1,
    "plate_number": "ABC1234",
    "owner_name": "John Doe",
    "is_authorized": true,
    "notes": "Company vehicle"
  }
]
```

#### 5. Get Recent Events
```http
GET /events/recent?minutes=60
```
Retrieve recent detection events.

**Query Parameters:**
- `minutes` (optional): Time window in minutes (default: 60)

**Response:**
```json
[
  {
    "id": 1,
    "plate_number": "ABC1234",
    "timestamp": "2026-02-18T10:30:00",
    "direction": "entry",
    "camera_id": "camera_01",
    "status": "allowed",
    "confidence": "0.95",
    "image_path": null
  }
]
```

### Example API Usage

**Using cURL:**
```bash
# Detect plates in an image
curl -X POST "http://127.0.0.1:8000/detect_image" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@car_image.jpg"

# Add authorized vehicle
curl -X POST "http://127.0.0.1:8000/vehicles" \
  -H "Content-Type: application/json" \
  -d '{"plate_number":"XYZ5678","is_authorized":true}'
```

**Using Python:**
```python
import requests

# Detect plates
with open("car_image.jpg", "rb") as f:
    response = requests.post(
        "http://127.0.0.1:8000/detect_image",
        files={"file": f}
    )
print(response.json())

# Add vehicle
response = requests.post(
    "http://127.0.0.1:8000/vehicles",
    json={"plate_number": "XYZ5678", "is_authorized": True}
)
```

---

## 🛠️ Technologies Used

### Core ML/AI
- **[Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)** - State-of-the-art object detection
- **[PyTorch](https://pytorch.org/)** - Deep learning framework
- **[OpenCV](https://opencv.org/)** - Computer vision and image processing

### Backend
- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern, fast web framework
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - SQL toolkit and ORM
- **[Pydantic](https://docs.pydantic.dev/)** - Data validation using Python type annotations

### Development
- **Python 3.8+** - Programming language
- **Uvicorn** - ASGI server for FastAPI

---

## 🔮 Future Enhancements

### Planned Features
- [ ] **OCR Integration** - Add EasyOCR/Tesseract to read plate text from detected regions
- [ ] **Multi-Camera Support** - Process multiple camera streams simultaneously
- [ ] **Web Dashboard** - React-based UI for managing vehicles and viewing events
- [ ] **Real-time Event Logging** - Automatically log detections from camera streams to database
- [ ] **Docker Support** - Containerize the entire system with `docker-compose.yml`
- [ ] **Performance Monitoring** - Add metrics and logging for production deployment
- [ ] **Access Control Logic** - Automatic gate control simulation based on vehicle authorization
- [ ] **Export Functionality** - CSV/PDF reports of detection events

### Potential Integrations
- Integration with parking management systems
- SMS/Email alerts for unauthorized vehicles
- Integration with traffic management APIs
- Mobile app for vehicle management

---

## 📊 Model Training

The YOLOv8 model was fine-tuned on a custom number plate dataset. Training configuration:

- **Base Model**: YOLOv8n (nano)
- **Dataset**: Custom annotated number plate images
- **Epochs**: 10
- **Image Size**: 640x640
- **Batch Size**: 4
- **Device**: CUDA (if available)

To retrain or fine-tune:
```bash
python -m anpr_system.training.train_numplate
```

Training outputs are saved to `runs/number_plate/yolov8n_numplate/`.

---

## 🤝 Contributing

This is a portfolio/resume project. Contributions and suggestions are welcome!

---

## 📝 License

This project is open source and available for educational and portfolio purposes.

---

## 👤 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)

---

## 🙏 Acknowledgments

- [Ultralytics](https://github.com/ultralytics) for YOLOv8
- [FastAPI](https://fastapi.tiangolo.com/) team for the excellent framework
- Open source computer vision community

---

**⭐ If you find this project useful, please consider giving it a star!**
