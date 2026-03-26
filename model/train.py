"""
YOLO11 Training Script for PIDray X-ray Threat Detection

Trains a YOLO11 model on the PIDray dataset (12 prohibited item classes).
Optimized for RTX 5050 (8GB VRAM).

Usage:
    python train.py                          # Default: YOLO11m, 100 epochs
    python train.py --model yolo11n.pt       # Use nano model (faster)
    python train.py --epochs 50 --batch 16   # Custom epochs/batch
    python train.py --resume                 # Resume from last.pt
"""

# Fix Windows ThreadPool deadlock during label scanning
import os
os.environ["NUMEXPR_MAX_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from ultralytics import YOLO
# Patch: force single-threaded label scanning to avoid deadlock
import ultralytics.utils
ultralytics.utils.NUM_THREADS = 1
import argparse
import torch


def get_device_info():
    """Print GPU info for verification."""
    if torch.cuda.is_available():
        gpu = torch.cuda.get_device_name(0)
        vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"🖥  GPU: {gpu}")
        print(f"💾 VRAM: {vram:.1f} GB")
        print(f"🔧 CUDA: {torch.version.cuda}")
        print(f"🐍 PyTorch: {torch.__version__}")
    else:
        print("⚠ No GPU detected! Training will be very slow on CPU.")
    print()


def train(args):
    """Run YOLO11 training on PIDray."""
    print("=" * 60)
    print("  YOLO11 Training — PIDray X-ray Threat Detection")
    print("=" * 60)
    
    get_device_info()
    
    # Load model
    if args.resume:
        model_path = os.path.join("runs", "detect", "train", "weights", "last.pt")
        if not os.path.exists(model_path):
            print(f"✗ Cannot resume: {model_path} not found")
            return
        print(f"📦 Resuming from: {model_path}")
        model = YOLO(model_path)
    else:
        print(f"📦 Loading pretrained model: {args.model}")
        model = YOLO(args.model)
    
    # Dataset config
    data_yaml = os.path.abspath(args.data)
    print(f"📂 Dataset config: {data_yaml}")
    print(f"🎯 Training for {args.epochs} epochs, batch={args.batch}, imgsz={args.imgsz}")
    print()
    
    # Train
    results = model.train(
        data=data_yaml,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        
        # Optimization
        optimizer="auto",       # AdamW with auto LR
        lr0=0.01,               # Initial learning rate
        lrf=0.01,               # Final LR factor (cosine decay)
        warmup_epochs=3.0,      # Warmup epochs
        weight_decay=0.0005,
        
        # Augmentation
        mosaic=1.0,             # Mosaic augmentation
        mixup=0.1,              # Mixup augmentation
        hsv_h=0.015,            # HSV hue augmentation
        hsv_s=0.7,              # HSV saturation
        hsv_v=0.4,              # HSV value
        fliplr=0.5,             # Horizontal flip
        flipud=0.0,             # No vertical flip for X-ray
        
        # Training config
        workers=0,              # 0 avoids Windows multiprocess hang
        patience=20,            # Early stopping patience
        save=True,              # Save checkpoints
        save_period=1,          # Save every epoch (restore point)
        val=True,               # Validate each epoch
        plots=True,             # Generate training plots
        
        # Device
        device=0,
        
        # Project/naming
        project="runs/detect",
        name="train",
        exist_ok=True,
    )
    
    print("\n" + "=" * 60)
    print("  Training Complete!")
    print("=" * 60)
    print(f"  Best weights: runs/detect/train/weights/best.pt")
    print(f"  Last weights: runs/detect/train/weights/last.pt")
    print(f"  Results:      runs/detect/train/")
    print(f"\n  Next step: python evaluate.py")
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train YOLO11 on PIDray")
    parser.add_argument("--model", default="yolo11m.pt",
                        help="Model variant: yolo11n.pt, yolo11s.pt, yolo11m.pt, yolo11l.pt, yolo11x.pt")
    parser.add_argument("--data", default="pidray.yaml",
                        help="Path to dataset YAML config")
    parser.add_argument("--epochs", type=int, default=100,
                        help="Number of training epochs")
    parser.add_argument("--batch", type=int, default=8,
                        help="Batch size (8 for 8GB VRAM)")
    parser.add_argument("--imgsz", type=int, default=640,
                        help="Input image size")
    parser.add_argument("--resume", action="store_true",
                        help="Resume training from last checkpoint")
    args = parser.parse_args()
    
    train(args)
