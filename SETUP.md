# Setup Guide - Tesseract26

Follow these steps to set up and run the Tesseract26 system locally.

## Prerequisites

- **Node.js**: v18 or higher
- **Python**: 3.9 or higher
- **YOLO Model Weights**: Ensure `model/weights/best.pt` is placed in the repository (included with the project)

## Environment Setup

### Option 1: Using Virtual Environment (Recommended)

1. **Create and activate a Python virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Verify activation**:
   ```bash
   python --version
   ```

## 🔌 Backend Setup

The FastAPI backend serves the YOLO model and handles threat detection inference.

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python main.py
```

**Expected Output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

- **API Base URL**: `http://localhost:8000`
- **API Documentation** (Swagger UI): `http://localhost:8000/docs`
- **Alternative Documentation** (ReDoc): `http://localhost:8000/redoc`

### 3. Test the Backend

```bash
curl http://localhost:8000/health
```

**Expected Response**:
```json
{"status":"running"}
```

## 🎨 Frontend Setup

The React-based frontend provides an interactive dashboard for image analysis and report generation.

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
npm run dev
```

**Expected Output**:
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
```

Access the application at `http://localhost:5173/`

### 3. Build for Production

```bash
npm run build
npm run preview
```

## 🤖 Model Setup

The model scripts are located in the `/model` directory and are used for training, evaluation, and inference.

### 1. Install Model Dependencies

```bash
cd model
pip install -r requirements.txt
```

### 2. Run Inference on a Single Image

```bash
python inference.py --source path/to/xray_image.jpg
```

### 3. Run Model Evaluation

```bash
python evaluate.py --weights weights/best.pt --data pidray.yaml
```

### 4. Train the Model (Optional)

```bash
python train.py --data pidray.yaml --epochs 100 --imgsz 640 --batch-size 32 --weights yolov11m.pt
```

## 📊 Preprocessing Pipeline

To prepare new datasets for training:

```bash
jupyter notebook preprocessing/PIDray_Preprocessing_Pipeline.ipynb
```

This notebook handles:
- Dataset standardization
- Class distribution analysis
- Data augmentation
- Train/validation/test split

## 🚀 Quick Start (All-in-One)

Once all components are set up, you can run them in separate terminals:

**Terminal 1** - Backend:
```bash
cd backend
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python main.py
```

**Terminal 2** - Frontend:
```bash
cd frontend
npm run dev
```

The system will be fully operational at:
- **Frontend Dashboard**: `http://localhost:5173/`
- **API Endpoint**: `http://localhost:8000`



For more information, see the main [README.md](README.md) or the component-specific README files in each directory (`backend/`, `frontend/`, `model/`).
