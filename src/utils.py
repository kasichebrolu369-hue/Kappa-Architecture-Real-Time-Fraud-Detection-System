"""
Utility functions for fraud detection system
"""

import logging
from typing import Dict, List, Any
import json
from datetime import datetime, timedelta
import hashlib
import uuid

logger = logging.getLogger(__name__)

class TransactionUtils:
    """Utility functions for transaction processing"""
    
    @staticmethod
    def validate_transaction(transaction: Dict) -> tuple[bool, str]:
        """Validate transaction structure"""
        required_fields = [
            'transaction_id', 'customer_id', 'amount', 'merchant',
            'timestamp', 'device', 'ip_address'
        ]
        
        for field in required_fields:
            if field not in transaction:
                return False, f"Missing required field: {field}"
        
        # Validate amount
        if transaction['amount'] <= 0:
            return False, "Amount must be positive"
        
        # Validate timestamp
        try:
            datetime.fromisoformat(transaction['timestamp'])
        except ValueError:
            return False, "Invalid timestamp format"
        
        return True, "Valid"
    
    @staticmethod
    def enrich_transaction(transaction: Dict) -> Dict:
        """Add computed fields to transaction"""
        # Add processing metadata
        transaction['ingestion_timestamp'] = datetime.utcnow().isoformat()
        transaction['hash'] = TransactionUtils.hash_transaction(transaction)
        transaction['processing_id'] = str(uuid.uuid4())
        
        return transaction
    
    @staticmethod
    def hash_transaction(transaction: Dict) -> str:
        """Generate hash of transaction for integrity checking"""
        key_fields = [
            transaction.get('customer_id'),
            transaction.get('amount'),
            transaction.get('merchant'),
            transaction.get('timestamp')
        ]
        combined = ''.join(str(f) for f in key_fields)
        return hashlib.sha256(combined.encode()).hexdigest()
    
    @staticmethod
    def anonymize_transaction(transaction: Dict) -> Dict:
        """Anonymize sensitive customer data"""
        anon_txn = transaction.copy()
        anon_txn['customer_id'] = f"CUST_{anon_txn['customer_id'][-4:]}"
        anon_txn['ip_address'] = anon_txn['ip_address'].rsplit('.', 1)[0] + '.***'
        return anon_txn


class AlertUtils:
    """Utility functions for alert handling"""
    
    SEVERITY_LEVELS = {
        'high': 0.7,
        'medium': 0.4,
        'low': 0.0
    }
    
    @staticmethod
    def get_severity(risk_score: float) -> str:
        """Get severity level from risk score"""
        if risk_score >= AlertUtils.SEVERITY_LEVELS['high']:
            return 'high'
        elif risk_score >= AlertUtils.SEVERITY_LEVELS['medium']:
            return 'medium'
        return 'low'
    
    @staticmethod
    def format_alert_message(alert: Dict) -> str:
        """Format alert for human-readable output"""
        severity = AlertUtils.get_severity(alert['risk_score'])
        
        return f"""
        FRAUD ALERT
        Customer: {alert['customer_id']}
        Amount: ${alert['amount']:,.2f}
        Risk Score: {alert['risk_score']:.2f}
        Severity: {severity.upper()}
        Location: {alert['location']}
        Timestamp: {alert['timestamp']}
        """
    
    @staticmethod
    def should_escalate(alert: Dict) -> bool:
        """Determine if alert should be escalated"""
        return alert['risk_score'] >= 0.8
    
    @staticmethod
    def deduplicate_alerts(alerts: List[Dict], window_seconds: int = 300) -> List[Dict]:
        """Remove duplicate alerts within time window"""
        unique_alerts = []
        seen = set()
        
        for alert in sorted(alerts, key=lambda x: x['timestamp']):
            alert_key = (alert['customer_id'], alert['transaction_id'])
            
            if alert_key not in seen:
                unique_alerts.append(alert)
                seen.add(alert_key)
        
        return unique_alerts


class FeatureEngineering:
    """Feature engineering utilities"""
    
    @staticmethod
    def extract_hour(timestamp: str) -> int:
        """Extract hour from timestamp"""
        try:
            dt = datetime.fromisoformat(timestamp)
            return dt.hour
        except:
            return 0
    
    @staticmethod
    def extract_day_of_week(timestamp: str) -> int:
        """Extract day of week (0=Monday, 6=Sunday)"""
        try:
            dt = datetime.fromisoformat(timestamp)
            return dt.weekday()
        except:
            return 0
    
    @staticmethod
    def is_business_hours(timestamp: str) -> bool:
        """Check if timestamp is during business hours (9am-5pm)"""
        hour = FeatureEngineering.extract_hour(timestamp)
        return 9 <= hour < 17
    
    @staticmethod
    def is_weekend(timestamp: str) -> bool:
        """Check if timestamp is on weekend"""
        day_of_week = FeatureEngineering.extract_day_of_week(timestamp)
        return day_of_week >= 5
    
    @staticmethod
    def calculate_velocity(transaction_amounts: List[float], window_seconds: int = 3600) -> float:
        """Calculate transaction velocity (amount per time unit)"""
        if not transaction_amounts or window_seconds <= 0:
            return 0.0
        
        total_amount = sum(transaction_amounts)
        return total_amount / (window_seconds / 3600)  # Per hour


class MetricsCalculator:
    """Calculate performance metrics"""
    
    @staticmethod
    def calculate_precision(tp: int, fp: int) -> float:
        """Precision = TP / (TP + FP)"""
        if (tp + fp) == 0:
            return 0.0
        return tp / (tp + fp)
    
    @staticmethod
    def calculate_recall(tp: int, fn: int) -> float:
        """Recall = TP / (TP + FN)"""
        if (tp + fn) == 0:
            return 0.0
        return tp / (tp + fn)
    
    @staticmethod
    def calculate_f1_score(precision: float, recall: float) -> float:
        """F1 = 2 * (Precision * Recall) / (Precision + Recall)"""
        if (precision + recall) == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)
    
    @staticmethod
    def calculate_metrics(tp: int, tn: int, fp: int, fn: int) -> Dict[str, float]:
        """Calculate comprehensive metrics"""
        precision = MetricsCalculator.calculate_precision(tp, fp)
        recall = MetricsCalculator.calculate_recall(tp, fn)
        f1 = MetricsCalculator.calculate_f1_score(precision, recall)
        accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'specificity': tn / (tn + fp) if (tn + fp) > 0 else 0
        }


class CacheUtils:
    """Cache utility functions"""
    
    @staticmethod
    def get_cache_key(*args) -> str:
        """Generate cache key from arguments"""
        key_parts = [str(arg) for arg in args]
        return ':'.join(key_parts)
    
    @staticmethod
    def should_refresh_cache(last_update: datetime, ttl_seconds: int) -> bool:
        """Check if cache should be refreshed"""
        if last_update is None:
            return True
        
        elapsed = (datetime.utcnow() - last_update).total_seconds()
        return elapsed >= ttl_seconds


if __name__ == "__main__":
    # Example usage
    transaction = {
        'transaction_id': 'TXN_001',
        'customer_id': 'CUST_1234',
        'amount': 1500.00,
        'merchant': 'Amazon',
        'timestamp': datetime.utcnow().isoformat(),
        'device': 'iPhone',
        'ip_address': '192.168.1.1'
    }
    
    # Validate
    is_valid, msg = TransactionUtils.validate_transaction(transaction)
    print(f"Valid: {is_valid} - {msg}")
    
    # Enrich
    enriched = TransactionUtils.enrich_transaction(transaction)
    print(f"Hash: {enriched['hash']}")
    
    # Alert severity
    alert = {'risk_score': 0.75, 'customer_id': 'CUST_001', 'transaction_id': 'TXN_001'}
    severity = AlertUtils.get_severity(alert['risk_score'])
    print(f"Severity: {severity}")
