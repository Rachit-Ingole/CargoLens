import base64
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

THREAT_LEVELS = {
    "HIGH": ["Gun", "Knife", "Bullet", "Baton", "Handcuffs"],
    "MEDIUM": ["Hammer", "Scissors", "Pliers", "Wrench", "Sprayer"],
    "LOW": ["Lighter", "Powerbank"],
}

COLORS = {
    "HIGH": (0, 0, 255),
    "MEDIUM": (0, 140, 255),
    "LOW": (255, 200, 0),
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


def get_threat_level(class_name: str) -> str:
    for level, classes in THREAT_LEVELS.items():
        if class_name in classes:
            return level
    return "LOW"


def draw_detections(image: np.ndarray, detections: list, risk_score: int) -> np.ndarray:
    annotated = image.copy()
    img_h, img_w = annotated.shape[:2]
    label_font = cv2.FONT_HERSHEY_SIMPLEX
    label_scale = max(0.45, min(img_w, img_h) / 1400)
    label_thickness = max(1, int(min(img_w, img_h) / 500))

    for det in detections:
        class_name = det["class"]
        confidence = det["confidence"]
        bbox = det["bbox"]

        level = get_threat_level(class_name)
        color = COLORS[level]

        x1 = int(bbox["x1"])
        y1 = int(bbox["y1"])
        x2 = int(bbox["x2"])
        y2 = int(bbox["y2"])

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
        label = f"{class_name} {confidence:.2f} [{level}]"
        (tw, th), _ = cv2.getTextSize(label, label_font, label_scale, label_thickness)
        label_text_color = (0, 0, 0) if level == "LOW" else (255, 255, 255)

        label_y_top = y1 - th - 10
        label_y_bottom = y1
        if label_y_top < 42:
            label_y_top = y1 + 2
            label_y_bottom = y1 + th + 12
            text_y = y1 + th + 2
        else:
            text_y = y1 - 6

        cv2.rectangle(
            annotated,
            (x1, label_y_top),
            (x1 + tw + 6, label_y_bottom),
            color,
            -1,
        )
        cv2.putText(
            annotated,
            label,
            (x1 + 3, text_y),
            label_font,
            label_scale,
            label_text_color,
            label_thickness,
            cv2.LINE_AA,
        )

    banner_color = (0, 0, 200) if risk_score >= 70 else (0, 100, 220) if risk_score >= 40 else (0, 180, 220) if risk_score > 0 else (0, 150, 0)
    status = "FLAGGED" if risk_score > 0 else "CLEAR"
    banner_text = f"{status} | Risk Score: {risk_score}/100 | {len(detections)} detection(s)"
    banner_h = max(42, int(img_h * 0.075))
    banner_font_scale = max(0.55, min(img_w, img_h) / 1200)
    banner_thickness = max(1, int(min(img_w, img_h) / 450))
    cv2.rectangle(annotated, (0, 0), (img_w, banner_h), banner_color, -1)
    cv2.putText(
        annotated,
        banner_text,
        (10, int(banner_h * 0.68)),
        cv2.FONT_HERSHEY_SIMPLEX,
        banner_font_scale,
        (255, 255, 255),
        banner_thickness,
        cv2.LINE_AA,
    )
    return annotated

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
        annotated_image = draw_detections(image, detections, risk_score)
        encoded_success, encoded_buffer = cv2.imencode(".png", annotated_image)
        if not encoded_success:
            raise HTTPException(status_code=500, detail="Failed to encode annotated image")
        annotated_base64 = base64.b64encode(encoded_buffer.tobytes()).decode("utf-8")

        return {
            "filename": file.filename,
            "num_threats": len(detections),
            "risk_score": risk_score,
            "flagged": risk_score > 0,
            "detections": detections,
            "weights_path": str(MODEL_WEIGHTS_PATH),
            "annotated_image_base64": annotated_base64,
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
