# 🛡️ CargoLens: AI-Driven Cargo Inspection and Automated Content Verification Framework

**CargoLens** is an advanced, AI-driven computer vision system designed to detect prohibited items, verify cargo content, and identify anomalies in X-ray security scans of cargo containers and baggage. It provides a complete end-to-end solution, featuring a YOLO11m-based deep learning model, a high-performance FastAPI backend, and an interactive React dashboard for real-time monitoring, risk assessment, and automated reporting.

---

## 🎯 Overview

CargoLens addresses critical gaps in automated cargo inspection by combining:
- **Real-time threat object detection** using state-of-the-art deep learning
- **Synthetic dataset generation** techniques to overcome limited real-world X-ray data
- **Risk scoring and threat categorization** for intelligent decision support
- **Hollow space analysis** to identify suspicious densities within cargo
- **Multi-task AI capabilities** including cargo classification, anomaly detection, and customs document verification

---

## 🏗️ System Architecture

![CargoLens System Architecture](docs/system-architecture.png)

### Architecture Overview

CargoLens implements a comprehensive 6-step cargo inspection pipeline:

1. **Officer Data Ingestion**: X-ray images and cargo manifests uploaded via the React dashboard
2. **Image Preprocessing & Normalization**: CLAHE contrast enhancement, noise reduction, standardization to 640×640 pixels using OpenCV
3. **Parallel Analysis**:
   - **YOLOv11 Object Detection**: Identifies 12 prohibited item categories
   - **Autoencoder Anomaly Scan**: Detects unusual density patterns and hollow spaces
4. **CLIP Manifest Cross-Check & Fusion**: Validates X-ray findings against cargo declarations, flags mismatches
5. **Parallel Output Modeling & Scoring**: 
   - Grad-CAM heatmaps highlight suspicious regions
   - Composite risk scoring combines detection + anomaly data
6. **Analyst Dashboard Output**: Annotated scans, bounding boxes, risk scores, and downloadable reports

---

## 🚀 Current Capabilities & Performance

### ✅ Current Features

- **Real-time Object Detection**: Identifies 12 threat categories using a custom-trained YOLO11m model
- **Dynamic Risk Scoring**: Calculates cumulative risk (0-100 scale) based on threat type and confidence
- **Threat Level Categorization**: Automatic `HIGH`, `MEDIUM`, `LOW` classification with color-coded indicators
- **Automated PDF Reporting**: Generates comprehensive detection reports with visualizations and metrics
- **Visual Bounding Boxes**: Annotated images with threat boxes, labels, and confidence scores

### 📊 Current Accuracy Metrics

| **Metric** | **Performance** | **Notes** |
| :--- | :--- | :--- |
| **Overall mAP@50** | **66.25%** | Across all 12 threat classes |
| **Handcuffs Detection** | 96.8% mAP | Highest performing class |
| **Pliers/Wrench Detection** | >92% mAP | Excellent performance on tools |
| **Bullet Detection** | 83.5% mAP | Strong detection capability |
| **Model Size** | YOLO11m | Optimized for speed/accuracy trade-off |
| **Inference Time** | <100ms per image | Real-time processing capability |
| **Training Dataset** | 38k images (PIDray subset) | Comprehensive threat coverage |

### 🎯 Detection Classes & Threat Levels

| **Threat Level** | **Classes** | **Color** | **Risk Weight** |
| :--- | :--- | :--- | :--- |
| **HIGH** | Gun, Knife, Bullet, Baton, Handcuffs | 🔴 Red | 20 pts each |
| **MEDIUM** | Hammer, Scissors, Pliers, Wrench, Sprayer | 🟠 Orange | 10 pts each |
| **LOW** | Lighter, Powerbank | 🟡 Yellow | 5 pts each |

---

## 🔮 Future Implementation Roadmap

### Phase 1: Enhanced Object Detection
- [ ] Increase model accuracy to >80% mAP across all classes
- [ ] Expand threat classes from 12 to 20+ categories (explosives, narcotics markers, etc.)
- [ ] Implement model ensemble techniques for improved detection robustness
- [ ] Add confidence calibration for more reliable threat scoring

### Phase 2: Synthetic Data & Dataset Expansion
- [ ] **Threat Image Projection (TIP)**: Digitally blend synthetic threat items into real X-ray backgrounds using Beer-Lambert law for physical realism
- [ ] **Image Superposition**: Layer multiple cargo elements to create complex, realistic training scenarios
- [ ] **Automatic Augmentation**: Generate >100k synthetic training images from limited source data
- [ ] **Roboflow Integration**: Publish augmented datasets to Roboflow for community contributions and collaborative training

### Phase 3: Advanced Inspection Tasks
- [ ] **Automated Content Verification (ACV)**: Classify cargo contents (e.g., apples, tires, electronics) and match against declarations
- [ ] **Heterogeneity Detection**: Identify uniform vs. mixed cargo to flag suspicious density anomalies
- [ ] **Hollow Space Analysis**: Detect suspicious voids, compartments, or density inconsistencies in cargo
- [ ] **Container Weight Prediction**: Use density estimates to predict total container weight and identify variances
- [ ] **Anomaly Detection**: Identify unusual shapes, textures, or density patterns that deviate from normal cargo
- [ ] **Image Comparison**: Cross-reference current scan against historical cargo profiles for anomaly detection
- [ ] **Risk Scoring Enhancement**: Assign automated suspicion scores to guide human operator review

### Phase 4: Customs & Documentation Integration
- [ ] **Bill of Lading (BOL) Processing**: Extract and validate Container ID, Seal Number, Total Weight
- [ ] **Commercial Invoice Analysis**: Parse HS codes, item descriptions, unit prices for regulatory compliance
- [ ] **Packing List Verification**: Validate package counts, dimensions, weights against declared inventory
- [ ] **Certificate of Origin Extraction**: Confirm country of manufacture and tariff eligibility
- [ ] **Cross-Document Consistency**: Automated validation of matching quantities, weights, and descriptions across BOL, Invoice, and Packing List
- [ ] **OCR Integration**: Digitize and process customs documentation automatically

---

## 📊 Datasets & Synthetic Data Generation

### Current Datasets

#### 1. **PIDray Dataset**
- **Source**: [PIDray GitHub](https://github.com/lutao2021/PIDray)
- **Content**: 38,000+ X-ray images of baggage/cargo with threat annotations
- **Classes**: 12 prohibited item categories
- **Role**: Primary training dataset for the current YOLO11m model
- **Coverage**: Diverse threat objects, backgrounds, and X-ray angles

#### 2. **Roboflow Cargo X-Ray Dataset**
- **Source**: [Roboflow Universe](https://universe.roboflow.com/lin-jhhi5/cargo-x-ray-images)
- **Content**: Community-contributed cargo X-ray images and annotations
- **Role**: Augmentation source and validation dataset
- **Integration**: Roboflow API for automated dataset versioning and preprocessing

### Synthetic Data Generation Techniques

#### 🎨 **Image Synthesis & Non-Empty Image Generation**

CargoLens employs advanced image synthesis techniques to generate realistic synthetic training data:

![Image Synthesis Process](docs/image-synthesis.jpeg)

**Synthesis Pipeline**:
1. **Object Extraction**: Extract threat objects from X-ray cargo images using pixel-wise division
2. **Composite Object Creation**: Blend extracted objects with diverse cargo backgrounds
3. **Volume Adjustment**: Dynamically decrease object volume to create realistic density variations
4. **Multi-Position Synthesis**: Generate multiple synthetic images with varied threat positions and intensities

**Physical Realism**:
- Apply Beer-Lambert law attenuation calculations: $I = I_0 \cdot e^{-\mu x}$
- Account for X-ray absorption by surrounding cargo
- Realistic shading and gradient preservation
- Artifact simulation (beam hardening, streaking)

**Benefits**:
- Overcomes shortage of real cargo X-ray data with illicit items
- Creates unlimited training examples from limited source material
- Maintains physical accuracy through attenuation modeling
- Enables controlled variation of threat positioning and intensity

#### � **Image Superposition & Layered Augmentation**

CargoLens stacks multiple cargo elements to create complex, realistic training scenarios:

![Image Superposition Examples](docs/superposition.png)

**Layering Techniques**:
1. **Multi-Layer Composition**: Stack multiple X-ray images with parameterized opacity to simulate dense, packed cargo
2. **Density Gradient Simulation**: Vary layer opacity to replicate natural density variations inside real containers
3. **Spatial Permutation**: Randomly reposition detected objects within the container frame
4. **Seamless Blending**: Use Poisson blending and alpha compositing for realistic boundaries
5. **Boundary Artifact Addition**: Simulate realistic X-ray artifacts at layer interfaces

**Output**: Generates 5-10x more training samples from original dataset
**Realism**: Maintains physical accuracy by respecting cargo packing physics and X-ray behavior

#### 🔄 **Data Augmentation Pipeline**

Standard transformations applied to expand dataset:
- **Geometric**: Rotation (±15°), translation (±10%), horizontal flip
- **Intensity**: Brightness adjustment, contrast enhancement, Gaussian noise (σ=0.01-0.05)
- **Morphological**: Random crop, zoom (0.8-1.2x), elastic deformation
- **Synthesis**: Apply TIP and superposition techniques

**Result**: From 38k original images → 200k+ augmented training samples

---

## 🔬 Preprocessing Pipeline

The preprocessing pipeline (`preprocessing/PIDray_Preprocessing_Pipeline.ipynb`) handles:

1. **Dataset Loading & Validation**
   - Load YOLO format annotations (`.txt` files)
   - Verify image integrity and annotation consistency
   - Identify and flag corrupted samples

2. **Class Distribution Analysis**
   - Analyze representation of each threat class
   - Identify imbalanced classes requiring augmentation
   - Generate distribution visualizations

3. **Data Normalization**
   - Standardize image sizes to 640×640 pixels
   - Normalize pixel values to [0, 1] range
   - Ensure consistent annotation format

4. **Synthetic Data Integration** (Future)
   - Apply TIP algorithm to generate synthetic samples
   - Apply image superposition augmentation
   - Blend synthetic and real data with class weighting

5. **Train/Validation/Test Split**
   - 70% training, 15% validation, 15% test sets
   - Stratified split to maintain class distribution
   - Generate YAML configuration for YOLO training

6. **Augmentation Application**
   - Apply albumentations library for efficient augmentation
   - Generate 5-10x more training samples
   - Validate augmented samples for quality

---

## 🕳️ Hollow Space & Anomaly Detection

A key innovation in CargoLens is the detection of **suspicious hollow spaces** and density anomalies within cargo:

### Detection Methodology

1. **Density Profiling**
   - Compute local pixel intensity (proxy for X-ray absorption)
   - Identify regions of significantly lower density than surrounding cargo
   - Flag compartments, voids, or cavities

2. **Spatial Analysis**
   - Use morphological operations to identify connected hollow regions
   - Compute region characteristics: size, shape factor, proximity to container edges
   - Flag suspicious patterns (e.g., rectangular cavities in organic cargo)

3. **Anomaly Scoring**
   - Assign suspicion score based on:
     - Void size relative to expected cargo dimensions
     - Detected threat objects near hollow regions
     - Consistency with declared cargo type
   - High scores trigger alerts for manual inspection

### Future Enhancements

- [ ] 3D reconstruction from multi-angle X-rays to improve void detection
- [ ] Machine learning models trained specifically on hollow-space characteristics
- [ ] Integration with cargo profile databases for contextual anomaly scoring
- [ ] Add-on module for dual-energy X-ray analysis (if available)

---

## 🛠️ Technology Stack

| **Layer** | **Technology** | **Purpose** |
| :--- | :--- | :--- |
| **ML/AI** | Ultralytics YOLO11m, OpenCV, NumPy, SciPy | Object detection, image processing |
| **Backend** | Python 3.9+, FastAPI, Uvicorn, Pydantic | REST API, request validation |
| **Frontend** | React 19, Vite, Tailwind CSS, Framer Motion, jsPDF | Dashboard, visualization, reporting |
| **Data** | Pandas, Albumentations, Matplotlib | Data processing, augmentation, visualization |
| **Deployment** | Docker, Python venv | Containerization, environment isolation |



> **Complete setup instructions**: See [SETUP.md](SETUP.md)

---

## ⚖️ Customs & Security Compliance

CargoLens is designed to support:
- **Harmonized System (HS) Code Verification**: Automated validation against commercial invoices
- **Cross-Document Consistency**: Automated BOL, Invoice, and Packing List validation
- **Container Identity Verification**: Tracking and seal number validation
- **Risk-Based Inspection**: Automated suspicion scoring for prioritization

Future phases will include full OCR-based document processing for seamless customs integration.

---

**Developed for Tesseract2026** — VIT Pune  
**Last Updated**: March 2026 | **Version**: 1.0.0
