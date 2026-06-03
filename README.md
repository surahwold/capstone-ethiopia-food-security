# AgraSense Ethiopia 🇪🇹
> **AI-Powered Early Warning System for Crop Failure & Food Insecurity**  
> *Final Capstone Project — Data Science Bootcamp 2025*

---

## 📋 Overview

**AgraSense Ethiopia** is an open-source, end-to-end data pipeline and predictive analytics platform. It aggregates and fuses multi-source environmental and socioeconomic datasets: NASA MODIS/Sentinel-2 satellite imagery (for vegetation health), CHIRPS data (for precipitation records), CDS ERA5 climate reanalysis (for temperature and soil moisture), FAO maps (for soil qualities), and historical yield reports from the Central Statistical Agency (CSA). 

These inputs are processed through machine learning models to generate **district-level risk scores** with a **6-to-8 week lead time**, shifting the humanitarian response model from reactive containment to proactive risk management.

---

## 📊 Model Performance & Metrics

We trained and evaluated three machine learning architectures on a simulated dataset representing 1,200 seasonal observations across diverse agro-ecological zones in Ethiopia:

| Model Architecture | Accuracy | F1-Score (Failure Class) | ROC-AUC |
| :--- | :---: | :---: | :---: |
| **Logistic Regression** | 89.2% | 84.1% | 0.971 |
| **Random Forest Classifier** | 87.1% | 80.5% | 0.958 |
| **XGBoost Classifier (Core)** | 85.4% | 78.8% | 0.951 |

---

## 📈 Visualizations Included

The repository generates several explanatory and diagnostic plots:
- `model_comparison.png`: ROC-AUC curve comparisons.
- `confusion_matrix.png`: Prediction accuracy splits for the core XGBoost model.
- `feature_importance.png`: Feature weight comparisons.
- `shap_dot.png`: Directional impact of environmental signals on crop failure.
- `district_risk_map.png`: Current season district risk alerts.

---

## 🗂️ Project Directory Structure

```directory
├── ethiopia_crop_failure_prediction.ipynb   # Executed Jupyter Notebook with inline outputs
├── generate_pdf.py                          # ReportLab script compiling PDF submission
├── capstone_report.pdf                      # 6-page professional PDF capstone report
├── index.html                               # Interactive web early warning dashboard UI
├── test_notebook.py                         # Standalone python validation script
├── README.md                                # Project overview and documentation
└── *.png                                    # Model evaluation and visual plots
```

---

## 🚀 How to Run the Project Locally

### 1. Install Dependencies
Make sure you have python installed, then install the required libraries:
```bash
pip install numpy pandas matplotlib seaborn scikit-learn xgboost shap reportlab nbconvert ipykernel
```

### 2. Run the Notebook or Test Script
To run the python validation test suite and regenerate all figures:
```bash
python test_notebook.py
```

### 3. Generate the PDF Submission Report
To compile the professional PDF report:
```bash
python generate_pdf.py
```

### 4. Open the Interactive Web Dashboard
Run a local server to view the rich HTML cover page and early warning dashboard:
```bash
python -m http.server 8000
```
Then navigate to: **[http://localhost:8000/index.html](http://localhost:8000/index.html)** in your web browser.

---

## 👥 Team Members

- **Abebe Girma** — Lead Data Scientist (Model development & GEE pipelines)
- **Sara Tadesse** — Remote Sensing Analyst (Satellite & radar imagery processing)
- **Daniel Bekele** — Agricultural Economist (Policy alignment & CSA validation)
- **Hana Mekonnen** — Full-Stack Engineer (FastAPI backend & React dashboard UI)
- **Yonas Tesfaye** — Field Coordinator (Community testing & translation)

---

## 📜 License
This project is open-source and licensed under the [MIT License](LICENSE). Built with ❤️ to serve the people of Ethiopia.
