# 🛡️ Tesseract - AI Threat Detection for X-ray Security

**Tesseract** is a high-speed X-ray baggage threat detection system developed for the **CIIBS Hackathon**. It uses a custom-trained **YOLO11m** model to identify 12 prohibited item categories in real-time, assigning a risk score based on the detected threats.

---

## 🚀 Key Features
- **12 Threat Categories**: Gun, Knife, Bullet, Handcuffs, Baton, Hammer, Scissors, Powerbank, Sprayer, Pliers, Wrench, Lighter.
- **Real-Time Analysis**: Processes X-ray scans in milliseconds.
- **Risk Scoring**: Automated assessment (Critical, High, Medium, Low).
- **Interactive Dashboard**: Streamlit interface for easy testing and visual proof.

## 📊 Performance Summary (Prototype)
- **Overall mAP@50**: **66.25%**
- **Handcuffs Accuracy**: **96.8% mAP**
- **Pliers/Wrench Accuracy**: **>92% mAP**
- **Bullet Accuracy**: **83.5% mAP**

---

## 🛠️ Setup & Installation
1.  **Clone the Repo**:
    ```bash
    git clone https://github.com/your-repo/tesseract.git
    cd tesseract
    ```
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the Dashboard**:
    ```bash
    streamlit run dashboard.py
    ```

---

## 📁 Repository Layout
```text
.
├── weights/
│   └── best.pt           # Custom trained YOLO11m weights
├── reports/
│   ├── results.png       # Training convergence plots
│   └── evaluation.json   # Per-class accuracy metrics
├── dashboard.py          # Streamlit Interactive App
├── inference.py          # Command-line detector CLI
├── pidray.yaml           # Dataset & Class Configuration
├── requirements.txt      # Project dependencies
└── .gitignore            # Clean push configuration
```

## 🏆 Hackathon Submission
This prototype demonstrates the feasibility of accelerating X-ray baggage screening using advanced AI. The model was trained on a 38k subset of the PIDray dataset to reach stability and competitive accuracy within an 8-hour window.

---
*Developed by Tesseract Team — Accelerating Security through AI.*
