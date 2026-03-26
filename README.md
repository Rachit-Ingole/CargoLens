# Tesseract26 - AI-Powered Threat Detection System

Tesseract26 is an advanced, AI-driven computer vision system designed to detect prohibited items and potential threats in images (such as X-ray security scans). It provides a complete end-to-end solution, featuring a YOLO-based deep learning model, a high-performance FastAPI backend, and an interactive, visually rich React frontend for real-time monitoring and reporting.

## 🚀 Key Features

- **Real-time Object Detection**: Identifies 12 categories of prohibited items using a custom-trained YOLO model.
- **Dynamic Risk Scoring**: Calculates a cumulative risk score (0-100) based on the type and confidence of the detected threats.
- **Threat Level Categorization**: Automatically classifies detected items into `HIGH`, `MEDIUM`, and `LOW` threat levels.
- **Automated Reporting**: Generates downloadable PDF evaluation reports complete with performance charts and risk categorizations using the frontend dashboard.
- **Visual Bounding Boxes**: Returns annotated images with color-coded bounding boxes and risk banners directly from the API.

## 📁 Project Structure

The repository is modularized into four primary domains:

- **`/backend`**: A FastAPI application that serves the YOLO model. It provides endpoints for health checks and image inference (`/predict`).
- **`/frontend`**: A modern React application (built with Vite, Tailwind CSS, and Framer Motion) acting as the user dashboard and reporting interface.
- **`/model`**: Contains the training, evaluation, and dashboarding scripts for the YOLO model, tailored for the PIDray dataset.
- **`/preprocessing`**: Data engineering pipelines and Jupyter notebooks for preparing the PIDray dataset for model training.

## 🎯 Detection Classes & Threat Levels

The system is trained to recognize the following classes, categorized by threat severity:

| **Threat Level** | **Classes** | **Indicator Color** |
| :--- | :--- | :--- |
| **HIGH** | Gun, Knife, Bullet, Baton, Handcuffs | Red |
| **MEDIUM** | Hammer, Scissors, Pliers, Wrench, Sprayer | Orange |
| **LOW** | Lighter, Powerbank | Yellow |

## 🛠️ Technology Stack

- **Machine Learning**: Ultralytics YOLO, OpenCV, NumPy
- **Backend**: Python, FastAPI, Uvicorn
- **Frontend**: React 19, Vite, Tailwind CSS, Framer Motion, jsPDF
- **Environment**: Node.js, Python Virtual Environments (`.venv`)

## ⚙️ Getting Started

### Prerequisites

- Node.js (v18+ recommended)
- Python 3.9+
- Trained YOLO model weights (`best.pt`) placed in `model/weights/best.pt`.

### 1. Backend Setup

Navigate to the `backend` directory, set up your Python environment, and start the FastAPI server:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
> The API will be available at `http://localhost:8000`.

### 2. Frontend Setup

Navigate to the `frontend` directory, install dependencies, and run the development server:

```bash
cd frontend
npm install
npm run dev
```
> The web application will be accessible at `http://localhost:3000`.

## 📡 API Reference

**`POST /predict`**
- **Description**: Submits an image for threat detection.
- **Parameters**: 
  - `file`: The image file upload (`multipart/form-data`).
  - `conf`: Minimum confidence threshold (default: `0.25`).
- **Response**: Returns JSON containing `num_threats`, `risk_score`, threat `detections`, and a Base64-encoded `annotated_image`.
