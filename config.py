"""Shared configuration for CardioGuard."""

APP_NAME = "CardioGuard"
APP_TAGLINE = "AI-powered cardiovascular risk assessment"

DATASET_PATH = "dataset.csv"
MODEL_PATH = "model.pkl"

FEATURE_COLUMNS = [
    "age",
    "sex",
    "cp",
    "trestbps",
    "chol",
    "fbs",
    "restecg",
    "thalach",
    "exang",
    "oldpeak",
    "slope",
    "ca",
    "thal",
]

FEATURE_LABELS = {
    "age": "Age",
    "sex": "Sex",
    "cp": "Chest Pain Type",
    "trestbps": "Resting Blood Pressure",
    "chol": "Serum Cholesterol",
    "fbs": "Fasting Blood Sugar > 120",
    "restecg": "Resting ECG",
    "thalach": "Max Heart Rate",
    "exang": "Exercise Angina",
    "oldpeak": "ST Depression",
    "slope": "ST Slope",
    "ca": "Major Vessels",
    "thal": "Thalassemia",
}

INPUT_RANGES = {
    "age": (1, 120),
    "sex": (0, 1),
    "cp": (0, 3),
    "trestbps": (80, 250),
    "chol": (100, 600),
    "fbs": (0, 1),
    "restecg": (0, 2),
    "thalach": (60, 220),
    "exang": (0, 1),
    "oldpeak": (0.0, 10.0),
    "slope": (0, 2),
    "ca": (0, 3),
    "thal": (1, 3),
}

SAMPLE_PROFILES = {
    "healthy": {
        "age": "45", "sex": "0", "cp": "0", "trestbps": "120", "chol": "180",
        "fbs": "0", "restecg": "0", "thalach": "165", "exang": "0",
        "oldpeak": "0.0", "slope": "2", "ca": "0", "thal": "1",
    },
    "moderate": {
        "age": "58", "sex": "1", "cp": "2", "trestbps": "140", "chol": "240",
        "fbs": "0", "restecg": "1", "thalach": "145", "exang": "0",
        "oldpeak": "1.2", "slope": "1", "ca": "1", "thal": "2",
    },
    "high_risk": {
        "age": "65", "sex": "1", "cp": "3", "trestbps": "160", "chol": "290",
        "fbs": "1", "restecg": "2", "thalach": "120", "exang": "1",
        "oldpeak": "3.5", "slope": "0", "ca": "2", "thal": "3",
    },
}
