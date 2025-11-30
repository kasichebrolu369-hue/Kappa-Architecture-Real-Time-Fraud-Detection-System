"""
Unit tests for Fraud Detection System
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.streaming.fraud_rules_engine import FraudDetectionRules
from src.utils import (
    TransactionUtils, AlertUtils, FeatureEngineering, MetricsCalculator
)
from src.models.fraud_detection_models import (
    IsolationForestModel, RandomForestModel, LogisticRegressionModel
)


class TestTransactionUtils:
    """Test transaction validation and utilities"""
    
    def test_validate_valid_transaction(self):
        """Test validation of valid transaction"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': 100.00,
            'merchant': 'Amazon',
            'timestamp': datetime.utcnow().isoformat(),
            'device': 'iPhone',
            'ip_address': '192.168.1.1'
        }
        is_valid, msg = TransactionUtils.validate_transaction(transaction)
        assert is_valid is True
    
    def test_validate_invalid_amount(self):
        """Test validation rejects negative amounts"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': -100.00,
            'merchant': 'Amazon',
            'timestamp': datetime.utcnow().isoformat(),
            'device': 'iPhone',
            'ip_address': '192.168.1.1'
        }
        is_valid, msg = TransactionUtils.validate_transaction(transaction)
        assert is_valid is False
    
    def test_validate_missing_field(self):
        """Test validation detects missing fields"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': 100.00,
        }
        is_valid, msg = TransactionUtils.validate_transaction(transaction)
        assert is_valid is False
    
    def test_anonymize_transaction(self):
        """Test transaction anonymization"""
        transaction = {
            'customer_id': 'CUST_12345',
            'ip_address': '192.168.1.100'
        }
        anon = TransactionUtils.anonymize_transaction(transaction)
        assert '12345' not in anon['customer_id']
        assert '100' not in anon['ip_address']


class TestAlertUtils:
    """Test alert utilities"""
    
    def test_severity_high_risk(self):
        """Test high risk severity"""
        severity = AlertUtils.get_severity(0.8)
        assert severity == 'high'
    
    def test_severity_medium_risk(self):
        """Test medium risk severity"""
        severity = AlertUtils.get_severity(0.5)
        assert severity == 'medium'
    
    def test_severity_low_risk(self):
        """Test low risk severity"""
        severity = AlertUtils.get_severity(0.2)
        assert severity == 'low'
    
    def test_should_escalate(self):
        """Test escalation decision"""
        alert = {'risk_score': 0.85, 'customer_id': 'CUST_001', 'transaction_id': 'TXN_001'}
        assert AlertUtils.should_escalate(alert) is True
        
        alert['risk_score'] = 0.7
        assert AlertUtils.should_escalate(alert) is False


class TestFeatureEngineering:
    """Test feature engineering utilities"""
    
    def test_extract_hour(self):
        """Test hour extraction"""
        ts = datetime(2024, 1, 1, 14, 30, 0).isoformat()
        hour = FeatureEngineering.extract_hour(ts)
        assert hour == 14
    
    def test_is_business_hours(self):
        """Test business hours detection"""
        ts_business = datetime(2024, 1, 1, 10, 0, 0).isoformat()
        assert FeatureEngineering.is_business_hours(ts_business) is True
        
        ts_after_hours = datetime(2024, 1, 1, 20, 0, 0).isoformat()
        assert FeatureEngineering.is_business_hours(ts_after_hours) is False
    
    def test_is_weekend(self):
        """Test weekend detection"""
        ts_saturday = datetime(2024, 1, 6, 10, 0, 0).isoformat()  # Saturday
        assert FeatureEngineering.is_weekend(ts_saturday) is True
        
        ts_monday = datetime(2024, 1, 1, 10, 0, 0).isoformat()  # Monday
        assert FeatureEngineering.is_weekend(ts_monday) is False
    
    def test_calculate_velocity(self):
        """Test velocity calculation"""
        amounts = [100.0, 200.0, 300.0]
        velocity = FeatureEngineering.calculate_velocity(amounts, window_seconds=3600)
        assert velocity == 0.16666666666666666  # 600 per hour


class TestMetricsCalculator:
    """Test metrics calculation"""
    
    def test_calculate_precision(self):
        """Test precision calculation"""
        precision = MetricsCalculator.calculate_precision(tp=90, fp=10)
        assert precision == 0.9
    
    def test_calculate_recall(self):
        """Test recall calculation"""
        recall = MetricsCalculator.calculate_recall(tp=90, fn=10)
        assert recall == 0.9
    
    def test_calculate_f1_score(self):
        """Test F1 score calculation"""
        f1 = MetricsCalculator.calculate_f1_score(precision=0.9, recall=0.8)
        assert abs(f1 - 0.8470588235294118) < 0.001
    
    def test_calculate_metrics(self):
        """Test comprehensive metrics"""
        metrics = MetricsCalculator.calculate_metrics(tp=80, tn=15, fp=5, fn=0)
        assert metrics['accuracy'] == 0.95
        assert metrics['precision'] == 0.941176
        assert metrics['recall'] == 1.0


class TestFraudDetectionRules:
    """Test fraud detection rules engine"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.config = {
            'fraud_rules.amount_anomaly_threshold': 5000,
            'fraud_rules.failed_otp_attempts': 3,
            'fraud_rules.high_frequency_window_seconds': 600,
            'fraud_rules.high_frequency_withdrawal_count': 5
        }
        self.rules = FraudDetectionRules(self.config)
    
    def test_amount_anomaly_detection(self):
        """Test high amount detection"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': 8000.00,
            'timestamp': datetime.utcnow().isoformat(),
            'otp_verified': True
        }
        is_anomaly, score = self.rules.check_amount_anomaly(transaction)
        assert is_anomaly is True
        assert score > 0
    
    def test_failed_otp_detection(self):
        """Test OTP failure detection"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': 100.00,
            'otp_verified': False,
            'timestamp': datetime.utcnow().isoformat(),
            'device': 'iPhone',
            'ip_address': '192.168.1.1',
            'location': 'New York',
            'country': 'USA',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'city': 'New York'
        }
        
        # First attempt
        is_fraud, _ = self.rules.check_failed_otp_attempts(transaction)
        assert is_fraud is False
        
        # Second attempt
        is_fraud, _ = self.rules.check_failed_otp_attempts(transaction)
        assert is_fraud is False
        
        # Third attempt - should trigger
        is_fraud, score = self.rules.check_failed_otp_attempts(transaction)
        assert is_fraud is True
    
    def test_velocity_attack_detection(self):
        """Test velocity attack detection"""
        base_timestamp = datetime.utcnow()
        
        # Create multiple transactions within window
        for i in range(6):
            transaction = {
                'transaction_id': f'TXN_{i}',
                'customer_id': 'CUST_001',
                'amount': 100.00,
                'timestamp': (base_timestamp + timedelta(seconds=i*30)).isoformat(),
                'otp_verified': True,
                'device': 'iPhone',
                'ip_address': '192.168.1.1',
                'location': 'New York',
                'country': 'USA',
                'latitude': 40.7128,
                'longitude': -74.0060,
                'city': 'New York',
                'transaction_type': 'withdrawal'
            }
            self.rules.check_velocity_attacks(transaction)
        
        # Last one should trigger
        is_velocity, score = self.rules.check_velocity_attacks(transaction)
        assert is_velocity is True
    
    def test_risk_score_calculation(self):
        """Test overall risk score"""
        transaction = {
            'transaction_id': 'TXN_001',
            'customer_id': 'CUST_001',
            'amount': 6000.00,  # High amount
            'timestamp': datetime.utcnow().isoformat(),
            'otp_verified': False,  # Failed OTP
            'device': 'iPhone',
            'ip_address': '192.168.1.1',
            'location': 'New York',
            'country': 'USA',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'city': 'New York',
            'transaction_type': 'transfer'
        }
        
        risk_score = self.rules.calculate_risk_score(transaction)
        assert 0 <= risk_score <= 1.0
        assert risk_score > 0  # Should have some risk


class TestMLModels:
    """Test ML models"""
    
    def setup_method(self):
        """Setup test data"""
        np.random.seed(42)
        n_samples = 100
        
        # Create synthetic data
        X = np.random.randn(n_samples, 5)
        y = (X[:, 0] + X[:, 1] > 1).astype(int)
        
        self.X_train = pd.DataFrame(X, columns=[f'feature_{i}' for i in range(5)])
        self.y_train = pd.Series(y)
    
    def test_isolation_forest_training(self):
        """Test Isolation Forest model"""
        model = IsolationForestModel()
        model.train(self.X_train)
        
        predictions = model.predict(self.X_train)
        assert len(predictions) == len(self.X_train)
        assert all(p in [-1, 1] for p in predictions)
    
    def test_random_forest_training(self):
        """Test Random Forest model"""
        model = RandomForestModel()
        model.train(self.X_train, self.y_train)
        
        predictions = model.predict(self.X_train)
        assert len(predictions) == len(self.X_train)
        assert all(p in [0, 1] for p in predictions)
    
    def test_logistic_regression_training(self):
        """Test Logistic Regression model"""
        model = LogisticRegressionModel()
        model.train(self.X_train, self.y_train)
        
        predictions = model.predict(self.X_train)
        assert len(predictions) == len(self.X_train)
        assert all(p in [0, 1] for p in predictions)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
