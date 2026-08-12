# CardioGuard — Heart Risk Assessment

An AI-powered web application that estimates cardiovascular disease risk using the [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease) (Cleveland). Built with Flask, scikit-learn Gradient Boosting, and a modern responsive UI.

## Project Structure

```
CardioGuard/
├── config.py            # Shared constants, sample profiles, validation ranges
├── dataset.csv          # UCI dataset (auto-generated)
├── train_model.py       # Download data & train model
├── model.pkl            # Trained model + metadata (auto-generated)
├── app.py               # Flask backend with risk tiers & recommendations
├── templates/
│   └── index.html       # Assessment form UI
├── static/
│   ├── style.css        # Teal medical theme
│   └── script.js        # Frontend logic & presets
├── requirements.txt
└── README.md
```

## Features

- **Gradient Boosting** classifier with cross-validation metrics and ROC-AUC tracking
- **Risk tiers** — Low, Moderate, and High based on probability thresholds
- **Personalized recommendations** based on patient inputs and risk level
- **Quick-load profiles** — Healthy, Moderate, and High-risk sample patients
- **Input validation** on both frontend and backend
- **Model stats sidebar** showing accuracy and ROC-AUC at runtime
- **Key influencing factors** displayed after each prediction

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Download dataset & train model

```bash
python train_model.py
```

This will fetch the UCI dataset, train a Gradient Boosting model, and save `model.pkl` with metrics and feature importance.

### 3. Run the web app

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## API Endpoints

| Endpoint       | Method | Description                          |
|----------------|--------|--------------------------------------|
| `/`            | GET    | Web UI                               |
| `/predict`     | POST   | JSON prediction with risk tier       |
| `/model-info`  | GET    | Model metrics and top features       |
| `/health`      | GET    | Server health check                  |

## Input Features

| Feature    | Description                        |
|------------|------------------------------------|
| age        | Age in years                       |
| sex        | 1 = Male, 0 = Female               |
| cp         | Chest pain type (0-3)              |
| trestbps   | Resting blood pressure (mm Hg)     |
| chol       | Serum cholesterol (mg/dl)          |
| fbs        | Fasting blood sugar > 120 mg/dl    |
| restecg    | Resting ECG results (0-2)          |
| thalach    | Max heart rate achieved            |
| exang      | Exercise induced angina            |
| oldpeak    | ST depression induced by exercise  |
| slope      | Slope of peak exercise ST segment  |
| ca         | Number of major vessels (0-3)      |
| thal       | Thalassemia (1-3)                  |

## Tech Stack

- **Backend:** Flask
- **ML:** scikit-learn (Gradient Boosting Classifier)
- **Data:** UCI ML Repository via `ucimlrepo`
- **Frontend:** HTML, CSS, JavaScript (DM Sans typography)

## Disclaimer

CardioGuard is for **educational purposes only**. It is not a substitute for professional medical advice, diagnosis, or treatment.
