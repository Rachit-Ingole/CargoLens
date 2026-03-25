"""
YOLO11 Evaluation Script for PIDray

Runs model.val() on the validation set and generates:
- Per-class AP, Precision, Recall
- mAP@50 and mAP@50-95
- Confusion matrix
- Summary report for CIIBS submission

Usage:
    python evaluate.py                                    # Default best.pt
    python evaluate.py --weights runs/detect/train/weights/best.pt
    python evaluate.py --split test_easy                  # Evaluate on easy split
"""

from ultralytics import YOLO
import argparse
import os
import json
import torch
from datetime import datetime


CLASS_NAMES = [
    "Baton", "Pliers", "Hammer", "Powerbank", "Scissors", "Wrench",
    "Gun", "Bullet", "Knife", "Handcuffs", "Sprayer", "Lighter"
]

# Threat severity for the report
THREAT_SEVERITY = {
    "Gun": "🔴 HIGH", "Knife": "🔴 HIGH", "Bullet": "🔴 HIGH", "Baton": "🔴 HIGH",
    "Hammer": "🟠 MEDIUM", "Handcuffs": "🟠 MEDIUM", "Scissors": "🟠 MEDIUM",
    "Pliers": "🟡 LOW", "Wrench": "🟡 LOW",
    "Lighter": "🟡 LOW", "Powerbank": "🟡 LOW", "Sprayer": "🟡 LOW",
}


def evaluate(args):
    """Run validation and generate evaluation report."""
    print("=" * 60)
    print("  YOLO11 Evaluation — PIDray X-ray Threat Detection")
    print("=" * 60)
    
    # Load model
    if not os.path.exists(args.weights):
        print(f"✗ Model weights not found: {args.weights}")
        print(f"  Run training first: python train.py")
        return
    
    print(f"📦 Loading model: {args.weights}")
    model = YOLO(args.weights)
    
    # Run validation
    print(f"📊 Running validation...")
    print(f"   Dataset: {args.data}")
    print(f"   Image size: {args.imgsz}")
    print()
    
    results = model.val(
        data=os.path.abspath(args.data),
        imgsz=args.imgsz,
        batch=args.batch,
        conf=0.001,          # Low conf for AP calculation
        iou=0.6,             # IoU threshold
        device=0 if torch.cuda.is_available() else "cpu",
        plots=True,          # Generates confusion matrix, PR curves
        save_json=True,      # Save COCO-format results
        project="runs/detect",
        name="evaluate",
        exist_ok=True,
    )
    
    # Extract metrics
    print("\n" + "=" * 60)
    print("  Evaluation Results")
    print("=" * 60)
    
    # Overall metrics
    mp = results.results_dict.get("metrics/precision(B)", 0)
    mr = results.results_dict.get("metrics/recall(B)", 0)
    map50 = results.results_dict.get("metrics/mAP50(B)", 0)
    map50_95 = results.results_dict.get("metrics/mAP50-95(B)", 0)
    
    print(f"\n  📈 Overall Metrics:")
    print(f"     Precision:    {mp:.4f}")
    print(f"     Recall:       {mr:.4f}")
    print(f"     mAP@50:       {map50:.4f}")
    print(f"     mAP@50-95:    {map50_95:.4f}")
    
    # Per-class metrics
    print(f"\n  📋 Per-Class Results:")
    print(f"  {'Class':>12s} | {'Precision':>9s} | {'Recall':>7s} | {'mAP@50':>7s} | {'mAP@50-95':>9s} | Severity")
    print(f"  {'-'*12}-+-{'-'*9}-+-{'-'*7}-+-{'-'*7}-+-{'-'*9}-+-{'-'*10}")
    
    report_data = {
        "timestamp": datetime.now().isoformat(),
        "model": args.weights,
        "overall": {
            "precision": float(mp),
            "recall": float(mr),
            "mAP50": float(map50),
            "mAP50_95": float(map50_95),
        },
        "per_class": {}
    }
    
    # Access per-class metrics from the results box
    if hasattr(results, 'box'):
        box = results.box
        for i, cls_name in enumerate(CLASS_NAMES):
            if i < len(box.ap50):
                p = box.p[i] if i < len(box.p) else 0
                r = box.r[i] if i < len(box.r) else 0
                ap50 = box.ap50[i]
                ap = box.ap[i] if i < len(box.ap) else 0
                severity = THREAT_SEVERITY.get(cls_name, "N/A")
                
                print(f"  {cls_name:>12s} | {p:9.4f} | {r:7.4f} | {ap50:7.4f} | {ap:9.4f} | {severity}")
                
                report_data["per_class"][cls_name] = {
                    "precision": float(p),
                    "recall": float(r),
                    "mAP50": float(ap50),
                    "mAP50_95": float(ap),
                    "severity": severity.split(" ")[1] if " " in severity else severity,
                }
    
    # Save report
    report_dir = "runs/detect/evaluate"
    os.makedirs(report_dir, exist_ok=True)
    
    report_path = os.path.join(report_dir, "evaluation_report.json")
    with open(report_path, "w") as f:
        json.dump(report_data, f, indent=2)
    
    print(f"\n  📄 Report saved: {report_path}")
    print(f"  📊 Plots saved:  {report_dir}/")
    print(f"     - confusion_matrix.png")
    print(f"     - PR_curve.png")
    print(f"     - F1_curve.png")
    print(f"\n  Next step: python inference.py --source <image_path>")
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate YOLO11 on PIDray")
    parser.add_argument("--weights", default="runs/detect/train/weights/best.pt",
                        help="Path to model weights")
    parser.add_argument("--data", default="pidray.yaml",
                        help="Path to dataset YAML config")
    parser.add_argument("--imgsz", type=int, default=640,
                        help="Input image size")
    parser.add_argument("--batch", type=int, default=8,
                        help="Batch size for evaluation")
    args = parser.parse_args()
    
    evaluate(args)
