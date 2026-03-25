import streamlit as st
import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO
import os
import json
from datetime import datetime

# --- SETTINGS ---
# Use the relative model path for portability
MODEL_PATH = "weights/best.pt"
CLASS_NAMES = [
    "Baton", "Pliers", "Hammer", "Powerbank", "Scissors", "Wrench",
    "Gun", "Bullet", "Knife", "Handcuffs", "Sprayer", "Lighter"
]
THREAT_LEVELS = {
    "CRITICAL": ["Gun", "Knife", "Bullet"],
    "HIGH":     ["Baton", "Handcuffs", "Sprayer"],
    "MEDIUM":   ["Hammer", "Scissors", "Powerbank"],
    "LOW":      ["Pliers", "Wrench", "Lighter"]
}
COLORS = {
    "CRITICAL": (255, 0, 0),    # Red
    "HIGH":     (255, 69, 0),   # orangeRed
    "MEDIUM":   (255, 165, 0),  # Orange
    "LOW":      (255, 255, 0),  # Yellow
    "CLEAR":    (0, 255, 0)     # Green
}

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Tesseract - PIDray Threat Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stAlert {
        border-radius: 10px;
    }
    .risk-banner {
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-weight: bold;
        font-size: 24px;
        margin-bottom: 20px;
    }
    .metric-card {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #4e73df;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://img.icons8.com/isometric/512/security-shield.png", width=100)
    st.title("🛡️ Tesseract AI")
    st.subheader("Control Panel")
    
    conf_threshold = st.slider("Confidence Threshold", 0.1, 1.0, 0.25, 0.05)
    iou_threshold = st.slider("IoU Threshold", 0.1, 1.0, 0.45, 0.05)
    
    st.divider()
    st.info(f"**Model**: YOLO11m (PIDray Prototype)\n\n**Device**: NVIDIA RTX 5050 - Active")
    
    if st.button("Reset Session"):
        st.cache_resource.clear()
        st.rerun()

# --- MODEL LOADING ---
@st.cache_resource
def load_model(path):
    if os.path.exists(path):
        return YOLO(path)
    return None

model = load_model(MODEL_PATH)

if not model:
    st.error(f"🚨 Model weight file not found at: `{MODEL_PATH}`. Please verify path.")
    st.stop()

# --- MAIN INTERFACE ---
st.title("📦 PIDray X-ray Threat Detection Dashboard")
st.write("Upload an X-ray image for real-time risk assessment and automated object detection.")

uploaded_file = st.file_uploader("Choose an X-ray image...", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    # 1. Image Read
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # 2. Inference
    with st.spinner("Analyzing scan with YOLO11m..."):
        results = model.predict(source=image, conf=conf_threshold, iou=iou_threshold, imgsz=512, verbose=False)
        result = results[0]
        
    # 3. Process Results
    detections = []
    max_level = "CLEAR"
    
    if result.boxes is not None and len(result.boxes) > 0:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            name = CLASS_NAMES[cls_id]
            
            # Determine Level
            det_level = "LOW"
            for lvl, classes in THREAT_LEVELS.items():
                if name in classes:
                    det_level = lvl
                    break
            
            # Update overall max level (Critical > High > Medium > Low > Clear)
            level_ranks = {"CLEAR": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
            if level_ranks[det_level] > level_ranks[max_level]:
                max_level = det_level
            
            detections.append({
                "class": name,
                "confidence": conf,
                "level": det_level,
                "box": box.xyxy[0].cpu().numpy()
            })

    # 4. Display Banner
    bg_colors = {"CLEAR": "#28a745", "LOW": "#ffda1a", "MEDIUM": "#fd7e14", "HIGH": "#dc3545", "CRITICAL": "#000000"}
    banner_text = "IMAGE CLEAR" if max_level == "CLEAR" else f"ALERT: {max_level} RISK DETECTED"
    
    st.markdown(f"""
        <div class="risk-banner" style="background-color: {bg_colors[max_level]}; color: {'white' if max_level != 'LOW' else 'black'}">
            {banner_text}
        </div>
    """, unsafe_allow_html=True)

    # 5. Visuals Columns
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Annotated Scan")
        # Draw on image
        annotated = image_rgb.copy()
        for det in detections:
            x1, y1, x2, y2 = det["box"].astype(int)
            color = COLORS[det["level"]]
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 3)
            # Label
            label = f"{det['class']} {det['confidence']:.2f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
            cv2.rectangle(annotated, (x1, y1 - th - 10), (x1 + tw, y1), color, -1)
            cv2.putText(annotated, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0) if det["level"] == "LOW" else (255, 255, 255), 2)
        
        st.image(annotated, use_container_width=True)

    with col2:
        st.subheader("Detection Analytics")
        if not detections:
            st.success("No prohibited items identified in scan.")
        else:
            st.warning(f"Total prohibited items found: {len(detections)}")
            
            # Sort detections by level severity
            detections.sort(key=lambda x: level_ranks[x["level"]], reverse=True)
            
            for det in detections:
                icon = "🔥" if det["level"] == "CRITICAL" else "⚠️" if det["level"] == "HIGH" else "🟠"
                with st.expander(f"{icon} {det['class']} - {det['confidence']:.1%}", expanded=True):
                    st.write(f"**Threat Severity**: {det['level']}")
                    st.write(f"**Bounding Box**: `{det['box'].round(1).tolist()}`")
        
        st.divider()
        st.subheader("Security Protocol")
        if max_level in ["HIGH", "CRITICAL"]:
            st.error("🚨 **RED ALERT**: High-risk threat detected. Stop baggage, detain owner, and perform manual inspection immediately.")
        elif max_level in ["MEDIUM", "LOW"]:
            st.warning("⚠️ **CAUTION**: Suspicious items found. Divert and perform secondary X-ray or manual swab test.")
        else:
            st.success("✅ **CLEAR**: No threats detected. Baggage is cleared for transit.")

else:
    # Static info when no file
    st.info("👋 Welcome! Upload an X-ray scan from the `datasets/pidray/images/val/` folder to test the AI model.")
    
    # Simple instructions
    st.markdown("""
    ### How it works:
    1. **Upload**: Drag and drop a PNG or JPEG X-ray scan.
    2. **Scan**: YOLO11m analyzes the scan for 12 prohibited categories.
    3. **Alert**: System assigns a risk score and protocol based on threat severity.
    """)

st.divider()
st.caption("Advanced AI Threat Detection System Prototype | Tesseract v1.0 | Google Deepmind Hackathon")
