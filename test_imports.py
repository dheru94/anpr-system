"""Quick test script to verify all imports and basic functionality."""

import sys
from pathlib import Path

print("=" * 60)
print("ANPR System - Quick Import Test")
print("=" * 60)

# Test 1: Config
print("\n[1] Testing config...")
try:
    from anpr_system.config import settings
    print("OK Config OK")
    print(f"  Weights path: {settings.NUMPLATE_WEIGHTS}")
    print(f"  DB URL: {settings.DB_URL}")
except Exception as e:
    print(f"FAILED Config failed: {e}")
    sys.exit(1)

# Test 2: Detection Service
print("\n[2] Testing detection service...")
try:
    from anpr_system.detection.service import ANPRDetector, PlateDetection
    print("OK Detection service imports OK")
except Exception as e:
    print(f"FAILED Detection service failed: {e}")
    sys.exit(1)

# Test 3: API Models
print("\n[3] Testing API models...")
try:
    from anpr_system.api.models import Vehicle, Event, init_db
    print("OK API models import OK")
except Exception as e:
    print(f"FAILED API models failed: {e}")
    sys.exit(1)

# Test 4: API Schemas
print("\n[4] Testing API schemas...")
try:
    from anpr_system.api.schemas import DetectResponse, VehicleCreate
    print("OK API schemas import OK")
except Exception as e:
    print(f"FAILED API schemas failed: {e}")
    sys.exit(1)

# Test 5: FastAPI App
print("\n[5] Testing FastAPI app...")
try:
    from anpr_system.api.main import app
    print("OK FastAPI app imports OK")
except Exception as e:
    print(f"FAILED FastAPI app failed: {e}")
    sys.exit(1)

# Test 6: Database initialization
print("\n[6] Testing database initialization...")
try:
    from anpr_system.api.models import init_db
    init_db()
    print("OK Database initialization OK")
except Exception as e:
    print(f"FAILED Database initialization failed: {e}")
    sys.exit(1)

# Test 7: Main entrypoint
print("\n[7] Testing main entrypoint...")
try:
    from numplate_detection import main
    print("OK Main entrypoint imports OK")
except Exception as e:
    print(f"FAILED Main entrypoint failed: {e}")
    sys.exit(1)

# Test 8: Check if model weights exist
print("\n[8] Checking model weights...")
weights_path = settings.NUMPLATE_WEIGHTS
if weights_path.exists():
    size_mb = weights_path.stat().st_size / (1024 * 1024)
    print(f"OK Model weights found: {weights_path}")
    print(f"  Size: {size_mb:.2f} MB")
else:
    print(f"WARNING Model weights not found at: {weights_path}")
    print("  You'll need to train the model first or update config.py")

print("\n" + "=" * 60)
print("All tests passed!")
print("=" * 60)
print("\nNext steps:")
print("  1. Run real-time demo: python numplate_detection.py --show")
print("  2. Start API server: uvicorn anpr_system.api.main:app --reload")
print("  3. Visit API docs: http://127.0.0.1:8000/docs")
