# 🛡️ CargoLens - ML Model Training & Inference

This directory contains all YOLO11m model training, evaluation, inference, and synthetic data generation scripts for the CargoLens cargo inspection framework.

---

## 📊 Current Model Performance

*Getting Better Everyday

| **Metric** | **Value** | **Details** |
| :--- | :--- | :--- |
| **Overall mAP@50** | 66.25% | Across all 12 threat classes |
| **Best Class (Handcuffs)** | 96.8% mAP | Exceptional detection accuracy |
| **Inference Speed** | <100ms | Per image on GPU |
| **Model Size** | ~45MB | YOLO11m weights |
| **Training Dataset** | 38k images | From PIDray dataset |
| **Classes** | 12 threat categories | Weapons, tools, contraband |

---

## 🎯 Threat Classes

### HIGH Risk (20 points each)
- Gun
- Knife
- Bullet
- Baton
- Handcuffs

### MEDIUM Risk (10 points each)
- Hammer
- Scissors
- Pliers
- Wrench
- Sprayer

### LOW Risk (5 points each)
- Lighter
- Powerbank

---

## 📁 Directory Structure

```
model/
├── train.py                    # YOLO training script
├── evaluate.py                 # Model evaluation and metrics
├── inference.py                # Single image inference
├── dashboard.py                # Streamlit interactive dashboard
├── pidray.yaml                 # Dataset configuration
├── requirements.txt            # Python dependencies
├── weights/
│   └── best.pt                # Pre-trained YOLO11m weights
├── reports/
│   ├── generate_pdf.py        # PDF report generation
│   └── evaluation.json        # Detailed metrics per class
└── README.md                   # This file
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- CUDA 11.8+ (for GPU acceleration, optional but recommended)
- Virtual environment setup (see [SETUP.md](../SETUP.md))

### 1. Install Dependencies

```bash
cd model
pip install -r requirements.txt
```

### 2. Run Inference on an Image

```bash
python inference.py --source /path/to/xray_image.jpg
```

**Output**:
- Annotated image with bounding boxes
- Detection results with confidence scores
- Risk assessment

### 3. Run the Dashboard

```bash
streamlit run dashboard.py
```

Access at `http://localhost:8501`

---

## 🛠️ Core Scripts

### 1. **inference.py** - Single Image Detection

Runs threat detection on a single X-ray image.

```bash
python inference.py \
  --source /path/to/image.jpg \
  --weights weights/best.pt \
  --conf 0.25 \
  --imgsz 640
```

**Arguments**:
- `--source`: Path to input image
- `--weights`: Path to YOLO weights (default: `weights/best.pt`)
- `--conf`: Confidence threshold (default: 0.25)
- `--imgsz`: Image size for inference (default: 640)

**Output**:
- Annotated image with detected threats
- Bounding boxes with class labels
- Confidence scores for each detection

---

### 2. **train.py** - Model Training

Trains YOLO11m model on the PIDray dataset.

```bash
python train.py \
  --data pidray.yaml \
  --weights yolov11m.pt \
  --epochs 100 \
  --imgsz 640 \
  --batch-size 32 \
  --device 0 \
  --patience 20
```

**Key Arguments**:
- `--data`: Path to dataset YAML configuration
- `--weights`: Initial weights (yolov11m.pt for pretraining)
- `--epochs`: Number of training epochs
- `--imgsz`: Input image size (640×640 recommended)
- `--batch-size`: Training batch size (adjust based on GPU memory)
- `--device`: GPU device ID (0 for first GPU, -1 for CPU)
- `--patience`: Early stopping patience (epochs without improvement)

**Output**:
- Best model weights (`weights/best.pt`)
- Training metrics and plots
- Validation results

---

### 3. **evaluate.py** - Model Evaluation

Evaluates model performance on test dataset.

```bash
python evaluate.py \
  --weights weights/best.pt \
  --data pidray.yaml \
  --batch-size 32 \
  --imgsz 640
```

**Generates**:
- Per-class accuracy metrics
- Confusion matrix
- Precision-Recall curves
- F1-score analysis
- Detailed evaluation report

**Output Files**:
- `confusion_matrix.png`
- `PR_curve.png`
- `F1_curve.png`
- `evaluation.json` (detailed metrics)

---

### 4. **dashboard.py** - Streamlit Dashboard

Interactive web interface for testing and visualization.

```bash
streamlit run dashboard.py
```

**Features**:
- Upload X-ray images directly
- Real-time threat detection
- Adjustable confidence threshold
- Risk score visualization
- Download annotated results

---

### 5. **reports/generate_pdf.py** - PDF Report Generation

Generates comprehensive detection reports.

```python
from reports.generate_pdf import generate_report

generate_report(
  image_path='xray.jpg',
  detections=[...],
  risk_score=75,
  output_path='report.pdf'
)
```

Includes:
- Input image with annotations
- Detection summary statistics
- Risk breakdown by threat level
- Performance metrics

---

## 📊 Dataset Configuration (pidray.yaml)

```yaml
path: /path/to/PIDray
train: images/train
val: images/val
test: images/test

nc: 12  # Number of classes
names:  # Class names
  0: gun
  1: knife
  2: bullet
  3: baton
  4: handcuffs
  5: hammer
  6: scissors
  7: pliers
  8: wrench
  9: sprayer
  10: lighter
  11: powerbank
```

---

## 🔄 Training Workflow

### Step 1: Prepare Dataset
Ensure PIDray dataset is organized:
```
PIDray/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
└── labels/
    ├── train/
    ├── val/
    └── test/
```

### Step 2: Update Dataset Configuration
Edit `pidray.yaml` with correct paths.

### Step 3: Start Training
```bash
python train.py --data pidray.yaml --epochs 100
```

### Step 4: Monitor Training
- Real-time metrics displayed in console
- Weights saved automatically when validation improves
- Best model saved as `weights/best.pt`

### Step 5: Evaluate Results
```bash
python evaluate.py --weights weights/best.pt --data pidray.yaml
```

### Step 6: Test on New Images
```bash
python inference.py --source test_image.jpg
```

---

## 🧪 Testing & Validation

### Validate Model on Test Set
```bash
python evaluate.py --weights weights/best.pt
```

### Test on Custom Images
Place test images in a folder and run:
```bash
python inference.py --source /path/to/images/ --weights weights/best.pt
```

### Compare Predictions vs Ground Truth
```bash
python evaluate.py --save-txt  # Saves predictions in YOLO format
```

---

## 📈 Performance Optimization

### Improving Accuracy
1. **Increase training epochs**: `--epochs 200`
2. **Apply data augmentation** in preprocessing pipeline
3. **Expand dataset** with synthetic data (TIP, superposition)
4. **Fine-tune hyperparameters**: Learning rate, batch size, augmentation strength

### Improving Speed
1. **Reduce image size**: `--imgsz 416` (trades accuracy for speed)
2. **Use smaller model**: YOLOv11s instead of v11m
3. **Enable model quantization**: For deployment optimization
4. **Multi-GPU training**: Distribute batch processing

### Memory Optimization
1. Reduce batch size: `--batch-size 8`
2. Use mixed precision training: `--device 0 --amp`
3. Gradient accumulation for larger effective batch sizes

---

## 🔮 Future Enhancements

- [ ] Synthetic data generation via Threat Image Projection (TIP)
- [ ] Image superposition augmentation for complex scenarios
- [ ] Ensemble models for improved robustness
- [ ] Confidence calibration for reliable uncertainty estimates
- [ ] Hollow space detection models
- [ ] Content classification models
- [ ] Anomaly detection components
- [ ] Model distillation for edge deployment

---

## 🛠️ Dependencies

See `requirements.txt`:
- **ultralytics**: YOLO framework
- **torch**: PyTorch deep learning library
- **torchvision**: Computer vision utilities
- **opencv-python**: Image processing
- **numpy, pandas**: Data manipulation
- **matplotlib, seaborn**: Visualization
- **streamlit**: Dashboard framework
- **reportlab**: PDF generation
- **albumentations**: Data augmentation

---

## 📚 Key References

- **PIDray Dataset**: https://github.com/lutao2021/PIDray
- **YOLO Documentation**: https://docs.ultralytics.com/
- **Roboflow Integration**: https://universe.roboflow.com/
- **PyTorch Docs**: https://pytorch.org/docs/

---

## 🚀 Deployment

### Docker Containerization
```bash
docker build -t tesseract-model:latest .
docker run --gpus all -p 8000:8000 tesseract-model:latest
```

### Export for Production
```bash
# Export to ONNX
yolo export model=weights/best.pt format=onnx

# Export to TensorRT
yolo export model=weights/best.pt format=engine
```

---

## 🐛 Troubleshooting

**CUDA Out of Memory**
- Reduce batch size: `--batch-size 8`
- Reduce image size: `--imgsz 416`

**Model not improving**
- Check dataset quality and annotations
- Increase training epochs
- Adjust learning rate

**Slow inference**
- Ensure GPU is being used (check with `nvidia-smi`)
- Reduce image size for faster processing

---

## 📧 Support

For issues or questions:
1. Check the [main README](../README.md) for system overview
2. Review [SETUP.md](../SETUP.md) for installation help
3. See [Backend README](../backend/README.md) for API issues

---

**Last Updated**: March 2026 | **Model Version**: YOLO11m | **Dataset**: PIDray (38k images)
