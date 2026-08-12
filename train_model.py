"""Download UCI Heart Disease dataset, train model, and save artifacts."""

import os
import joblib
import pandas as pd
from ucimlrepo import fetch_ucirepo
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score

from config import DATASET_PATH, MODEL_PATH, FEATURE_COLUMNS, FEATURE_LABELS


def download_dataset():
    """Fetch heart disease dataset from UCI ML Repository."""
    print("Fetching dataset from UCI ML Repository (id=45)...")
    heart_disease = fetch_ucirepo(id=45)

    X = heart_disease.data.features
    y = heart_disease.data.targets

    df = pd.concat([X, y], axis=1)
    df.columns = FEATURE_COLUMNS + ["target"]
    df["target"] = (df["target"] > 0).astype(int)

    df.to_csv(DATASET_PATH, index=False)
    print(f"Dataset saved to {DATASET_PATH} ({len(df)} rows)")
    return df


def train_and_save(df):
    """Train Gradient Boosting classifier and save model with metadata."""
    X = df[FEATURE_COLUMNS]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", GradientBoostingClassifier(
            n_estimators=150,
            max_depth=4,
            learning_rate=0.08,
            random_state=42,
        )),
    ])
    pipeline.fit(X_train, y_train)

    classifier = pipeline.named_steps["classifier"]
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)
    cv_scores = cross_val_score(pipeline, X, y, cv=5, scoring="accuracy")

    print(f"\nTest accuracy: {accuracy:.2%}")
    print(f"ROC-AUC score: {auc:.3f}")
    print(f"Cross-validation accuracy: {cv_scores.mean():.2%} (+/- {cv_scores.std():.2%})")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["No Disease", "Disease"]))

    importances = dict(zip(FEATURE_COLUMNS, classifier.feature_importances_.tolist()))
    ranked = sorted(importances.items(), key=lambda x: x[1], reverse=True)

    artifact = {
        "model": pipeline,
        "features": FEATURE_COLUMNS,
        "feature_labels": FEATURE_LABELS,
        "feature_importance": importances,
        "metrics": {
            "accuracy": round(float(accuracy), 4),
            "roc_auc": round(float(auc), 4),
            "cv_mean": round(float(cv_scores.mean()), 4),
            "cv_std": round(float(cv_scores.std()), 4),
        },
        "top_features": [
            {"name": name, "label": FEATURE_LABELS[name], "importance": round(float(score), 4)}
            for name, score in ranked[:5]
        ],
    }

    joblib.dump(artifact, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")


def main():
    if os.path.exists(DATASET_PATH):
        print(f"Loading existing {DATASET_PATH}...")
        df = pd.read_csv(DATASET_PATH)
    else:
        df = download_dataset()

    train_and_save(df)


if __name__ == "__main__":
    main()
