# Tesseract26 Backend

FastAPI backend for Tesseract26 project.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the server:
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

## Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /predict` - Run threat detection on uploaded image

### Predict Example

```bash
curl -X POST "http://localhost:8000/predict?conf=0.25" \
   -F "file=@/path/to/xray.png"
```
