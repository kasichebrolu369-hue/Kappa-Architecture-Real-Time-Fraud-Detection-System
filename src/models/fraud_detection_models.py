"""
Machine Learning Models for Fraud Detection
Isolation Forest, Random Forest, and Logistic Regression
"""

import pickle
import logging
from typing import Dict, Tuple, List
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    precision_recall_curve, f1_score, accuracy_score
)
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IsolationForestModel:
    """Anomaly detection using Isolation Forest"""
    
    def __init__(self, n_estimators: int = 100, contamination: float = 0.05):
        self.model = IsolationForest(
            n_estimators=n_estimators,
            contamination=contamination,
            random_state=42,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.feature_names = None
    
    def train(self, X_train: pd.DataFrame) -> None:
        """Train Isolation Forest"""
        logger.info("Training Isolation Forest...")
        X_scaled = self.scaler.fit_transform(X_train)
        self.model.fit(X_scaled)
        self.feature_names = X_train.columns.tolist()
        logger.info("Isolation Forest training completed")
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict anomalies (-1: anomaly, 1: normal)"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Get anomaly scores"""
        X_scaled = self.scaler.transform(X)
        return -self.model.score_samples(X_scaled)  # Higher = more anomalous
    
    def save(self, filepath: str) -> None:
        """Save model to disk"""
        joblib.dump(self.model, filepath)
        logger.info(f"Isolation Forest model saved to {filepath}")
    
    def load(self, filepath: str) -> None:
        """Load model from disk"""
        self.model = joblib.load(filepath)
        logger.info(f"Isolation Forest model loaded from {filepath}")


class RandomForestModel:
    """Classification using Random Forest"""
    
    def __init__(self, n_estimators: int = 100, max_depth: int = 15):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'
        )
        self.scaler = StandardScaler()
        self.feature_names = None
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """Train Random Forest"""
        logger.info("Training Random Forest...")
        X_scaled = self.scaler.fit_transform(X_train)
        self.model.fit(X_scaled, y_train)
        self.feature_names = X_train.columns.tolist()
        logger.info("Random Forest training completed")
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict class"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Get probability of fraud"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)[:, 1]  # Probability of fraud
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance"""
        importances = self.model.feature_importances_
        return {
            name: importance
            for name, importance in zip(self.feature_names, importances)
        }
    
    def save(self, filepath: str) -> None:
        """Save model to disk"""
        joblib.dump(self.model, filepath)
        logger.info(f"Random Forest model saved to {filepath}")
    
    def load(self, filepath: str) -> None:
        """Load model from disk"""
        self.model = joblib.load(filepath)
        logger.info(f"Random Forest model loaded from {filepath}")


class LogisticRegressionModel:
    """Binary classification using Logistic Regression"""
    
    def __init__(self, max_iter: int = 1000, threshold: float = 0.5):
        self.model = LogisticRegression(
            max_iter=max_iter,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.threshold = threshold
        self.feature_names = None
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """Train Logistic Regression"""
        logger.info("Training Logistic Regression...")
        X_scaled = self.scaler.fit_transform(X_train)
        self.model.fit(X_scaled, y_train)
        self.feature_names = X_train.columns.tolist()
        logger.info("Logistic Regression training completed")
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict class"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Get probability of fraud"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)[:, 1]  # Probability of fraud
    
    def save(self, filepath: str) -> None:
        """Save model to disk"""
        joblib.dump(self.model, filepath)
        logger.info(f"Logistic Regression model saved to {filepath}")
    
    def load(self, filepath: str) -> None:
        """Load model from disk"""
        self.model = joblib.load(filepath)
        logger.info(f"Logistic Regression model loaded from {filepath}")


class EnsembleModel:
    """Ensemble of multiple fraud detection models"""
    
    def __init__(self):
        self.isolation_forest = IsolationForestModel()
        self.random_forest = RandomForestModel()
        self.logistic_regression = LogisticRegressionModel()
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series) -> None:
        """Train all models"""
        logger.info("Training ensemble models...")
        
        # Train supervised models
        self.random_forest.train(X_train, y_train)
        self.logistic_regression.train(X_train, y_train)
        
        # Train unsupervised model
        self.isolation_forest.train(X_train)
        
        logger.info("Ensemble training completed")
    
    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, Dict]:
        """
        Predict using ensemble voting
        Returns: (final_prediction, prediction_details)
        """
        # Get predictions from each model
        rf_proba = self.random_forest.predict_proba(X)
        lr_proba = self.logistic_regression.predict_proba(X)
        if_scores = self.isolation_forest.predict_proba(X)
        
        # Normalize IF scores to 0-1 range
        if_scores_normalized = (if_scores - if_scores.min()) / (if_scores.max() - if_scores.min() + 1e-10)
        
        # Average probabilities (weighted ensemble)
        ensemble_score = (
            0.4 * rf_proba +
            0.3 * lr_proba +
            0.3 * if_scores_normalized
        )
        
        # Binary prediction with threshold
        predictions = (ensemble_score > 0.5).astype(int)
        
        prediction_details = {
            'random_forest_score': rf_proba,
            'logistic_regression_score': lr_proba,
            'isolation_forest_score': if_scores_normalized,
            'ensemble_score': ensemble_score,
            'predictions': predictions
        }
        
        return predictions, prediction_details
    
    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict:
        """Evaluate ensemble model"""
        predictions, _ = self.predict(X_test)
        
        metrics = {
            'accuracy': accuracy_score(y_test, predictions),
            'precision': classification_report(y_test, predictions, output_dict=True)['1']['precision'],
            'recall': classification_report(y_test, predictions, output_dict=True)['1']['recall'],
            'f1': f1_score(y_test, predictions),
            'confusion_matrix': confusion_matrix(y_test, predictions).tolist(),
        }
        
        logger.info(f"Ensemble Metrics: {metrics}")
        return metrics
    
    def save(self, directory: str) -> None:
        """Save all models"""
        import os
        os.makedirs(directory, exist_ok=True)
        
        self.isolation_forest.save(f"{directory}/isolation_forest.pkl")
        self.random_forest.save(f"{directory}/random_forest.pkl")
        self.logistic_regression.save(f"{directory}/logistic_regression.pkl")
        
        logger.info(f"Ensemble models saved to {directory}")
    
    def load(self, directory: str) -> None:
        """Load all models"""
        self.isolation_forest.load(f"{directory}/isolation_forest.pkl")
        self.random_forest.load(f"{directory}/random_forest.pkl")
        self.logistic_regression.load(f"{directory}/logistic_regression.pkl")
        
        logger.info(f"Ensemble models loaded from {directory}")


def main():
    """Example: Train and evaluate models"""
    # Generate synthetic data
    logger.info("Generating synthetic training data...")
    n_samples = 5000
    n_features = 10
    
    X = np.random.randn(n_samples, n_features)
    y = np.random.randint(0, 2, n_samples)
    # Add some signal
    y[X[:, 0] + X[:, 1] > 2] = 1
    
    X_df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(n_features)])
    y_series = pd.Series(y, name="fraud_label")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_df, y_series, test_size=0.2, random_state=42
    )
    
    # Train ensemble
    ensemble = EnsembleModel()
    ensemble.train(X_train, y_train)
    
    # Evaluate
    metrics = ensemble.evaluate(X_test, y_test)
    print(f"\nEnsemble Metrics:\n{metrics}")
    
    # Save models
    ensemble.save("models/trained_models")


if __name__ == "__main__":
    main()
