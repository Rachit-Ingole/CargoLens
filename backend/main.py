from pathlib import Path

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO


CLASS_NAMES = [
    "Baton", "Pliers", "Hammer", "Powerbank", "Scissors", "Wrench",
    "Gun", "Bullet", "Knife", "Handcuffs", "Sprayer", "Lighter"
]

THREAT_WEIGHTS = {
    "Gun": 10,
    "Knife": 9,
    "Bullet": 8,
    "Baton": 7,
    "Hammer": 5,
    "Handcuffs": 6,
    "Scissors": 4,
    "Pliers": 3,
    "Wrench": 3,
    "Sprayer": 5,
    "Powerbank": 2,
    "Lighter": 2,
}

MODEL_WEIGHTS_PATH = Path(__file__).resolve().parent.parent / "model" / "weights" / "best.pt"
_MODEL = None


def get_model() -> YOLO:
    global _MODEL
    if _MODEL is None:
        if not MODEL_WEIGHTS_PATH.exists():
            raise FileNotFoundError(f"Model weights not found at {MODEL_WEIGHTS_PATH}")
        _MODEL = YOLO(str(MODEL_WEIGHTS_PATH))
    return _MODEL


def calculate_risk_score(detections: list) -> int:
    if not detections:
        return 0

    total_risk = 0.0
    for det in detections:
        class_name = det["class"]
        confidence = det["confidence"]
        severity = THREAT_WEIGHTS.get(class_name, 1)
        total_risk += severity * confidence * 10

    return min(100, int(round(total_risk)))

app = FastAPI(title="Tesseract26 API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to Tesseract26 API"}

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "tesseract26-backend",
        "model_weights_exists": MODEL_WEIGHTS_PATH.exists(),
        "model_loaded": _MODEL is not None,
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...), conf: float = Query(0.25, ge=0.0, le=1.0)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are supported")

    try:
        file_bytes = await file.read()
        np_array = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image data")

        model = get_model()
        results = model.predict(source=image, conf=conf, verbose=False)
        result = results[0]

        detections = []
        if result.boxes is not None and len(result.boxes) > 0:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                confidence = float(box.conf[0])
                xyxy = box.xyxy[0].cpu().tolist()
                class_name = CLASS_NAMES[cls_id] if cls_id < len(CLASS_NAMES) else f"class_{cls_id}"

                detections.append(
                    {
                        "class": class_name,
                        "confidence": round(confidence, 4),
                        "bbox": {
                            "x1": round(xyxy[0], 1),
                            "y1": round(xyxy[1], 1),
                            "x2": round(xyxy[2], 1),
                            "y2": round(xyxy[3], 1),
                        },
                    }
                )

        risk_score = calculate_risk_score(detections)

        return {
            "filename": file.filename,
            "num_threats": len(detections),
            "risk_score": risk_score,
            "flagged": risk_score > 0,
            "detections": detections,
            "weights_path": str(MODEL_WEIGHTS_PATH),
        }
    except HTTPException:
        raise
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}") from exc

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
