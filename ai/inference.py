"""
YOLO11 Inference & Risk Scoring for PIDray X-ray Threat Detection

Processes X-ray images and produces:
- Annotated images with color-coded bounding boxes
- Risk score (0-100) per image
- JSON alert report per image
- Flagged vs Clear classification

Usage:
    python inference.py --source path/to/xray.png           # Single image
    python inference.py --source path/to/folder/             # Folder of images
    python inference.py --source path/to/xray.png --conf 0.3 # Custom confidence
"""

from ultralytics import YOLO
import argparse
import os
import json
import cv2
import numpy as np
from datetime import datetime
from pathlib import Path


# ─── Class definitions ───────────────────────────────────────
CLASS_NAMES = [
    "Baton", "Pliers", "Hammer", "Powerbank", "Scissors", "Wrench",
    "Gun", "Bullet", "Knife", "Handcuffs", "Sprayer", "Lighter"
]

# Threat severity weights (used for risk score calculation)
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

# Threat categories for color coding
THREAT_LEVELS = {
    "HIGH":   ["Gun", "Knife", "Bullet", "Baton", "Handcuffs"],
    "MEDIUM": ["Hammer", "Scissors", "Pliers", "Wrench", "Sprayer"],
    "LOW":    ["Lighter", "Powerbank"],
}

# Box colors (BGR for OpenCV)
COLORS = {
    "HIGH":   (0, 0, 255),     # Red
    "MEDIUM": (0, 140, 255),   # Orange
    "LOW":    (0, 255, 255),    # Yellow
    "CLEAR":  (0, 255, 0),     # Green
}


def get_threat_level(class_name: str) -> str:
    """Get threat level for a class name."""
    for level, classes in THREAT_LEVELS.items():
        if class_name in classes:
            return level
    return "LOW"


def calculate_risk_score(detections: list) -> int:
    """
    Calculate a 0-100 risk score for an image based on detections.
    
    Formula: score = min(100, sum(severity_weight × confidence × 10))
    
    - Multiple high-threat items → score approaches 100
    - Single low-threat item with low confidence → low score
    - No detections → score = 0
    """
    if not detections:
        return 0
    
    total_risk = 0.0
    for det in detections:
        class_name = det["class"]
        confidence = det["confidence"]
        severity = THREAT_WEIGHTS.get(class_name, 1)
        
        # Each detection contributes: severity × confidence × 10
        total_risk += severity * confidence * 10
    
    return min(100, int(round(total_risk)))


def draw_detections(image: np.ndarray, detections: list, risk_score: int) -> np.ndarray:
    """
    Draw color-coded bounding boxes, labels, and risk score on the image.
    """
    annotated = image.copy()
    h, w = annotated.shape[:2]
    
    # Font settings
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = max(0.5, min(w, h) / 1200)
    thickness = max(1, int(min(w, h) / 400))
    
    for det in detections:
        class_name = det["class"]
        confidence = det["confidence"]
        bbox = det["bbox"]  # [x1, y1, x2, y2]
        level = get_threat_level(class_name)
        color = COLORS[level]
        
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # Draw bounding box
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness + 1)
        
        # Draw label background
        label = f"{class_name} {confidence:.2f} [{level}]"
        (tw, th), _ = cv2.getTextSize(label, font, font_scale, thickness)
        cv2.rectangle(annotated, (x1, y1 - th - 10), (x1 + tw + 4, y1), color, -1)
        cv2.putText(annotated, label, (x1 + 2, y1 - 5), font, font_scale, 
                    (255, 255, 255), thickness, cv2.LINE_AA)
    
    # Draw risk score banner at top
    banner_h = int(50 * (min(w, h) / 800))
    
    if risk_score >= 70:
        banner_color = (0, 0, 200)
        status = "FLAGGED - HIGH RISK"
    elif risk_score >= 40:
        banner_color = (0, 100, 220)
        status = "FLAGGED - MODERATE RISK"
    elif risk_score > 0:
        banner_color = (0, 180, 220)
        status = "FLAGGED - LOW RISK"
    else:
        banner_color = (0, 150, 0)
        status = "CLEAR"
    
    # Banner
    overlay = annotated.copy()
    cv2.rectangle(overlay, (0, 0), (w, banner_h), banner_color, -1)
    cv2.addWeighted(overlay, 0.7, annotated, 0.3, 0, annotated)
    
    # Banner text
    banner_text = f"{status} | Risk Score: {risk_score}/100 | {len(detections)} threat(s) detected"
    banner_font_scale = max(0.4, min(w, h) / 1500)
    cv2.putText(annotated, banner_text, (10, int(banner_h * 0.65)), 
                font, banner_font_scale, (255, 255, 255), thickness, cv2.LINE_AA)
    
    return annotated


def generate_alert_report(image_path: str, detections: list, risk_score: int) -> dict:
    """Generate a structured alert report for an image."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "image": os.path.basename(image_path),
        "image_path": str(image_path),
        "risk_score": risk_score,
        "risk_level": "HIGH" if risk_score >= 70 else "MODERATE" if risk_score >= 40 else "LOW" if risk_score > 0 else "CLEAR",
        "flagged": risk_score > 0,
        "num_threats": len(detections),
        "detections": [],
        "summary": "",
    }
    
    for det in detections:
        report["detections"].append({
            "class": det["class"],
            "confidence": round(det["confidence"], 4),
            "threat_level": get_threat_level(det["class"]),
            "severity_weight": THREAT_WEIGHTS.get(det["class"], 1),
            "bbox": {
                "x1": round(det["bbox"][0], 1),
                "y1": round(det["bbox"][1], 1),
                "x2": round(det["bbox"][2], 1),
                "y2": round(det["bbox"][3], 1),
            }
        })
    
    # Generate human-readable summary
    if not detections:
        report["summary"] = "No prohibited items detected. Image is CLEAR."
    else:
        items = [f"{d['class']} ({d['confidence']:.1%})" for d in detections]
        report["summary"] = (
            f"ALERT: {len(detections)} prohibited item(s) detected — "
            f"{', '.join(items)}. Risk Score: {risk_score}/100."
        )
    
    return report


def run_inference(args):
    """Run inference on images and generate annotated outputs + reports."""
    print("=" * 60)
    print("  YOLO11 Inference — X-ray Threat Detection & Risk Scoring")
    print("=" * 60)
    
    # Load model
    if not os.path.exists(args.weights):
        print(f"✗ Model weights not found: {args.weights}")
        print(f"  Run training first: python train.py")
        return
    
    print(f"📦 Model: {args.weights}")
    model = YOLO(args.weights)
    
    # Resolve input
    source = args.source
    if os.path.isdir(source):
        image_exts = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
        image_files = [
            os.path.join(source, f) for f in sorted(os.listdir(source))
            if Path(f).suffix.lower() in image_exts
        ]
        print(f"📂 Source folder: {source} ({len(image_files)} images)")
    else:
        image_files = [source]
        print(f"🖼  Source image: {source}")
    
    if not image_files:
        print("✗ No images found!")
        return
    
    # Output directory
    output_dir = args.output
    os.makedirs(output_dir, exist_ok=True)
    reports_dir = os.path.join(output_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    print(f"📁 Output: {output_dir}")
    print(f"🎯 Confidence threshold: {args.conf}")
    print(f"📐 Image size: {args.imgsz}")
    print()
    
    all_reports = []
    flagged_count = 0
    clear_count = 0
    
    for img_path in image_files:
        if not os.path.exists(img_path):
            print(f"  ⚠ File not found: {img_path}")
            continue
        
        # Run YOLO detection
        results = model.predict(
            source=img_path,
            conf=args.conf,
            iou=args.iou,
            imgsz=args.imgsz,
            verbose=False,
        )
        
        # Parse results
        result = results[0]
        image = cv2.imread(img_path)
        
        detections = []
        if result.boxes is not None and len(result.boxes) > 0:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                xyxy = box.xyxy[0].cpu().numpy()  # [x1, y1, x2, y2]
                
                class_name = CLASS_NAMES[cls_id] if cls_id < len(CLASS_NAMES) else f"class_{cls_id}"
                
                detections.append({
                    "class": class_name,
                    "confidence": conf,
                    "bbox": xyxy.tolist(),
                })
        
        # Calculate risk score
        risk_score = calculate_risk_score(detections)
        
        # Generate annotated image
        annotated = draw_detections(image, detections, risk_score)
        
        # Save annotated image
        img_name = Path(img_path).stem
        prefix = "FLAGGED" if risk_score > 0 else "CLEAR"
        output_name = f"[{prefix}]_{img_name}.png"
        output_path = os.path.join(output_dir, output_name)
        cv2.imwrite(output_path, annotated)
        
        # Generate and save report
        report = generate_alert_report(img_path, detections, risk_score)
        all_reports.append(report)
        
        report_path = os.path.join(reports_dir, f"{img_name}_report.json")
        with open(report_path, "w") as f:
            json.dump(report, f, indent=2)
        
        # Console output
        if risk_score >= 70:
            icon = "🚨"
        elif risk_score > 0:
            icon = "⚠️"
        else:
            icon = "✅"
        
        threat_str = ", ".join([f"{d['class']}({d['confidence']:.2f})" for d in detections]) or "None"
        print(f"  {icon} {os.path.basename(img_path):30s} | Risk: {risk_score:3d}/100 | Threats: {threat_str}")
        
        if risk_score > 0:
            flagged_count += 1
        else:
            clear_count += 1
    
    # Save batch report
    batch_report = {
        "timestamp": datetime.now().isoformat(),
        "model": args.weights,
        "total_images": len(all_reports),
        "flagged": flagged_count,
        "clear": clear_count,
        "average_risk_score": sum(r["risk_score"] for r in all_reports) / max(len(all_reports), 1),
        "images": all_reports,
    }
    
    batch_report_path = os.path.join(output_dir, "batch_report.json")
    with open(batch_report_path, "w") as f:
        json.dump(batch_report, f, indent=2)
    
    # Summary
    print(f"\n{'='*60}")
    print(f"  Inference Summary")
    print(f"{'='*60}")
    print(f"  Total images:   {len(all_reports)}")
    print(f"  🚨 Flagged:     {flagged_count}")
    print(f"  ✅ Clear:        {clear_count}")
    print(f"  Avg risk score: {batch_report['average_risk_score']:.1f}/100")
    print(f"\n  📁 Annotated images: {output_dir}/")
    print(f"  📄 Reports:          {reports_dir}/")
    print(f"  📋 Batch report:     {batch_report_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLO11 X-ray Threat Detection Inference")
    parser.add_argument("--source", required=True,
                        help="Path to image file or folder of images")
    parser.add_argument("--weights", default="weights/best.pt",
                        help="Path to model weights")
    parser.add_argument("--conf", type=float, default=0.25,
                        help="Confidence threshold for detections")
    parser.add_argument("--iou", type=float, default=0.45,
                        help="IoU threshold for NMS")
    parser.add_argument("--imgsz", type=int, default=512,
                        help="Input image size")
    parser.add_argument("--output", default="runs/detect/inference",
                        help="Output directory for results")
    args = parser.parse_args()
    
    run_inference(args)
