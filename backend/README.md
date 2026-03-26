# CargoLens Backend

FastAPI-based REST API backend for the CargoLens cargo inspection framework. This service handles image validation, YOLO model inference, anomaly detection, risk scoring, and threat categorization.

## Quick Setup

> **For complete setup instructions**, see [SETUP.md](../SETUP.md) in the project root.

### Prerequisites
- Python 3.9 or higher
- YOLO weights (`../model/weights/best.pt`)

### Installation

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create and activate virtual environment (recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   python main.py
   ```

## API Access

- **Base URL**: `http://localhost:8000`
- **API Documentation** (Swagger UI): `http://localhost:8000/docs`
- **Alternative Docs** (ReDoc): `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

## 📡 Available Endpoints

### 1. Health Check
```
GET /health
```
Returns server status.

**Response**:
```json
{"status": "running"}
```

### 2. Threat Detection
```
POST /predict
```
Analyzes X-ray image for prohibited items and returns detection results with annotated image.

**Parameters**:
- `file` (multipart/form-data): X-ray image file
- `conf` (float): Confidence threshold (default: 0.25, range: 0.0-1.0)

**Response**:
```json
{
  "num_threats": 3,
  "risk_score": 75,
  "detections": [
    {
      "class": "Knife",
      "confidence": 0.94,
      "threat_level": "HIGH",
      "bbox": [120, 150, 250, 300]
    }
  ],
  "annotated_image_base64": "iVBORw0KGgo..."
}
```

## 🧪 Usage Examples

### cURL Test

```bash
# Health check
curl http://localhost:8000/health

# Threat detection
curl -X POST "http://localhost:8000/predict?conf=0.25" \
   -F "file=@/path/to/xray.png"
```

### Python

```python
import requests

with open('xray.png', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:8000/predict',
        files=files,
        params={'conf': 0.25}
    )

result = response.json()
print(f"Risk Score: {result['risk_score']}")
print(f"Threats Found: {result['num_threats']}")
```

### JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('file', imageFile);

const response = await fetch('http://localhost:8000/predict?conf=0.25', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(`Risk Score: ${result.risk_score}`);
```

## 🏗️ Architecture

The backend performs:
1. **Image Validation**: Verifies image format and integrity
2. **Preprocessing**: Prepares image for model inference (resizing, normalization)
3. **Model Inference**: Runs YOLO11m object detection
4. **Risk Calculation**: Computes cumulative risk score based on detections
5. **Threat Categorization**: Assigns threat levels (HIGH/MEDIUM/LOW)
6. **Annotation**: Generates bounding boxes and labels on detected threats
7. **Response Encoding**: Returns Base64-encoded annotated image with JSON metadata

## 📊 Threat Scores

| **Threat Level** | **Classes** | **Points Each** |
| :--- | :--- | :--- |
| HIGH | Gun, Knife, Bullet, Baton, Handcuffs | 20 points |
| MEDIUM | Hammer, Scissors, Pliers, Wrench, Sprayer | 10 points |
| LOW | Lighter, Powerbank | 5 points |

**Risk Score Calculation**: Sum of (confidence × threat_level_points) for all detections

## 🔧 Configuration

Edit `main.py` to customize:
- **Model Path**: Location of YOLO weights
- **Default Confidence Threshold**: `0.25` (adjustable via API parameter)
- **Host/Port**: Server binding address
- **CORS Settings**: For cross-origin requests from frontend
