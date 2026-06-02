"""
Model training and evaluation module.
Trains multiple classification models and selects the best performer.
"""

import logging
from typing import Tuple, Dict
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    roc_curve,
)

logger = logging.getLogger(__name__)


def train_models(
    df: pd.DataFrame,
    test_split: float = 0.2,
) -> Tuple:
    """
    Train multiple models and return the best performer.

    Args:
        df: DataFrame with features and Target column
        test_split: Train-test split ratio (default: 0.2)

    Returns:
        Tuple of (best_model, X_test, y_test, metrics_dict)

    Raises:
        ValueError: If DataFrame is missing required columns
    """
    logger.info("Starting model training pipeline")

    required_features = ["MA_5", "MA_10", "Return", "Volatility", "Momentum", "RSI", "Target"]
    missing = [f for f in required_features if f not in df.columns]

    if missing:
        raise ValueError(f"Missing required features: {missing}")

    X = df[["MA_5", "MA_10", "Return", "Volatility", "Momentum", "RSI"]]
    y = df["Target"]

    split = int(len(df) * (1 - test_split))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    logger.info(f"Train set: {len(X_train)} samples | Test set: {len(X_test)} samples")
    logger.info(f"Class distribution - Train: {y_train.value_counts().to_dict()}")

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, max_depth=5, random_state=42, n_jobs=-1
        ),
        "SVM": SVC(kernel="rbf", probability=True, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100, random_state=42, learning_rate=0.1
        ),
    }

    best_model = None
    best_f1 = 0
    all_metrics = {}

    for name, model in models.items():
        logger.info(f"\nTraining: {name}")

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]

        # Calculate comprehensive metrics
        acc = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_pred_proba)

        metrics = {
            "accuracy": acc,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "auc_roc": auc,
        }

        all_metrics[name] = metrics

        logger.info(f"Accuracy:  {acc:.4f}")
        logger.info(f"Precision: {precision:.4f}")
        logger.info(f"Recall:    {recall:.4f}")
        logger.info(f"F1 Score:  {f1:.4f}")
        logger.info(f"AUC-ROC:   {auc:.4f}")
        logger.info(f"\nConfusion Matrix:\n{confusion_matrix(y_test, y_pred)}")
        logger.info(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")

        if f1 > best_f1:
            best_f1 = f1
            best_model = model
            best_model_name = name

    logger.info(f"\n{'='*60}")
    logger.info(f"Best Model: {best_model_name} with F1-Score: {best_f1:.4f}")
    logger.info(f"{'='*60}")

    return best_model, X_test, y_test, all_metrics


def save_model(model, filepath: str = "models/best_model.pkl") -> None:
    """
    Save trained model to disk.

    Args:
        model: Trained model object
        filepath: Path to save model
    """
    try:
        with open(filepath, "wb") as f:
            pickle.dump(model, f)
        logger.info(f"Model saved to {filepath}")
    except Exception as e:
        logger.error(f"Error saving model: {str(e)}")
        raise


def load_model(filepath: str = "models/best_model.pkl"):
    """
    Load trained model from disk.

    Args:
        filepath: Path to saved model

    Returns:
        Loaded model object
    """
    try:
        with open(filepath, "rb") as f:
            model = pickle.load(f)
        logger.info(f"Model loaded from {filepath}")
        return model
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        raise