"""Flask web app for CardioGuard heart disease risk assessment."""

import os
import joblib
from flask import Flask, render_template, request, jsonify

from config import (
    APP_NAME,
    APP_TAGLINE,
    MODEL_PATH,
    FEATURE_COLUMNS,
    FEATURE_LABELS,
    INPUT_RANGES,
    SAMPLE_PROFILES,
)

app = Flask(__name__)
model_data = None


def load_model():
    global model_data
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"{MODEL_PATH} not found. Run 'python train_model.py' first."
        )
    model_data = joblib.load(MODEL_PATH)


def validate_input(data):
    """Validate and parse feature values from request payload."""
    parsed = {}
    errors = []

    for feature in FEATURE_COLUMNS:
        if feature not in data:
            errors.append(f"Missing field: {FEATURE_LABELS[feature]}")
            continue

        try:
            value = float(data[feature])
        except (TypeError, ValueError):
            errors.append(f"{FEATURE_LABELS[feature]} must be a number")
            continue

        low, high = INPUT_RANGES[feature]
        if not (low <= value <= high):
            errors.append(
                f"{FEATURE_LABELS[feature]} must be between {low} and {high}"
            )
            continue

        parsed[feature] = value

    return parsed, errors


def risk_level(probability):
    """Map disease probability to a human-readable risk tier."""
    pct = probability * 100
    if pct < 30:
        return "Low", "low"
    if pct < 60:
        return "Moderate", "moderate"
    return "High", "high"


def health_recommendations(probability, input_values):
    """Generate contextual wellness tips based on risk and inputs."""
    tips = []
    pct = probability * 100

    if input_values.get("trestbps", 0) >= 140:
        tips.append("Resting blood pressure is elevated — consider regular monitoring.")
    if input_values.get("chol", 0) >= 240:
        tips.append("Cholesterol levels are high — a heart-healthy diet may help.")
    if input_values.get("exang", 0) == 1:
        tips.append("Exercise-induced angina reported — consult a cardiologist.")
    if input_values.get("fbs", 0) == 1:
        tips.append("Elevated fasting blood sugar — discuss diabetes screening with your doctor.")

    if pct >= 60:
        tips.append("Schedule a comprehensive cardiac evaluation as soon as possible.")
    elif pct >= 30:
        tips.append("Adopt regular exercise and reduce sodium intake to lower risk.")
    else:
        tips.append("Maintain current healthy habits and annual wellness check-ups.")

    return tips[:4]


def top_patient_factors(input_values):
    """Highlight which global features most influence this specific prediction."""
    importances = model_data.get("feature_importance", {})
    if not importances:
        return []

    scored = []
    for name, weight in importances.items():
        value = input_values.get(name, 0)
        scored.append({
            "name": name,
            "label": FEATURE_LABELS[name],
            "value": value,
            "weight": round(float(weight), 4),
        })

    scored.sort(key=lambda x: x["weight"], reverse=True)
    return scored[:3]


@app.route("/")
def index():
    return render_template(
        "index.html",
        app_name=APP_NAME,
        app_tagline=APP_TAGLINE,
        sample_profiles=SAMPLE_PROFILES,
        feature_labels=FEATURE_LABELS,
    )


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "model_loaded": model_data is not None,
        "app": APP_NAME,
    })


@app.route("/model-info")
def model_info():
    if model_data is None:
        return jsonify({"error": "Model not loaded"}), 503

    return jsonify({
        "model": "Gradient Boosting Classifier",
        "features": FEATURE_COLUMNS,
        "metrics": model_data.get("metrics", {}),
        "top_features": model_data.get("top_features", []),
    })


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400

        input_values, errors = validate_input(data)
        if errors:
            return jsonify({"error": errors[0], "details": errors}), 400

        model = model_data["model"]
        input_list = [input_values[f] for f in FEATURE_COLUMNS]

        prediction = int(model.predict([input_list])[0])
        probability = model.predict_proba([input_list])[0]
        disease_prob = float(probability[1])

        level_label, level_class = risk_level(disease_prob)

        result = {
            "prediction": prediction,
            "label": "Elevated Cardiovascular Risk" if prediction == 1 else "Low Cardiovascular Risk",
            "risk_level": level_label,
            "risk_class": level_class,
            "confidence": round(float(max(probability)) * 100, 1),
            "probability_no_disease": round(float(probability[0]) * 100, 1),
            "probability_disease": round(float(probability[1]) * 100, 1),
            "recommendations": health_recommendations(disease_prob, input_values),
            "key_factors": top_patient_factors(input_values),
        }
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    load_model()
    app.run(debug=True, port=5000)
