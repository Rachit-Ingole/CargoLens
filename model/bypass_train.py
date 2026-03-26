import os, sys
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

# ============================================================
# CRITICAL FIX: Python 3.14 breaks multiprocessing.pool.ThreadPool
# on Windows with ultralytics. We replace ThreadPool with a
# generator-based sequential executor BEFORE importing ultralytics.
# ============================================================
import multiprocessing.pool

class SequentialPool:
    """Drop-in replacement for ThreadPool that runs everything sequentially."""
    def __init__(self, *args, **kwargs):
        pass
    
    def imap(self, func=None, iterable=None, **kwargs):
        # Handle both positional and keyword args
        if func is None:
            func = kwargs.get('fn')
        for item in iterable:
            yield func(item)
    
    def imap_unordered(self, func=None, iterable=None, **kwargs):
        return self.imap(func=func, iterable=iterable, **kwargs)
    
    def map(self, func=None, iterable=None, **kwargs):
        return list(self.imap(func=func, iterable=iterable, **kwargs))
    
    def close(self):
        pass
    
    def join(self):
        pass
    
    def terminate(self):
        pass
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        pass

# Monkey-patch before any import
multiprocessing.pool.ThreadPool = SequentialPool

print("=" * 60)
print("  YOLO11 Training — PIDray (Python 3.14 ThreadPool Fix)")
print("=" * 60)
print(f"  Python: {sys.version}")
print(f"  ThreadPool: Patched to SequentialPool")
sys.stdout.flush()

from ultralytics import YOLO
import torch

if torch.cuda.is_available():
    print(f"  GPU: {torch.cuda.get_device_name(0)}")
    print(f"  VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
print("=" * 60)
sys.stdout.flush()

model = YOLO("yolo11m.pt")
model.train(
    data="pidray.yaml",
    epochs=10,          # Final Prototype Pass
    imgsz=512,          # Reduced from 640 for 2x Speed
    batch=12,           # Optimized for 8GB VRAM
    patience=10,
    save_period=1,       # SAVE AFTER EVERY EPOCH
    device=0,
    workers=0,
    optimizer="AdamW",
    lr0=0.01,
    lrf=0.001,
    warmup_epochs=3,
    mosaic=1.0,
    fliplr=0.5,
    hsv_h=0.0,
    hsv_s=0.0,
    hsv_v=0.4,
    cache=False,
    project="runs",     
    name="pidray_prototype",
    exist_ok=True,
)
