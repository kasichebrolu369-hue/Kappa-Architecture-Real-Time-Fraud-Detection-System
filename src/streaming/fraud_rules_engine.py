"""
Real-Time Fraud Detection Rules Engine
Implements rule-based fraud detection logic
"""

import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import math

logger = logging.getLogger(__name__)

class FraudDetectionRules:
    """Implements various fraud detection rules"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.customer_transaction_history = {}
        self.customer_location_history = {}
        self.customer_device_history = {}
        self.failed_otp_attempts = {}
        self.ip_blacklist = set()
    
    def check_amount_anomaly(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check if transaction amount is unusual for this customer
        Returns: (is_anomaly, anomaly_score)
        """
        customer_id = transaction['customer_id']
        amount = transaction['amount']
        threshold = self.config.get('fraud_rules.amount_anomaly_threshold', 5000)
        
        if amount > threshold:
            anomaly_score = min(1.0, (amount - threshold) / (threshold * 2))
            return True, anomaly_score
        
        return False, 0.0
    
    def check_failed_otp_attempts(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check for too many failed OTP attempts
        Returns: (is_fraud_indicator, risk_score)
        """
        customer_id = transaction['customer_id']
        otp_verified = transaction.get('otp_verified', True)
        max_attempts = self.config.get('fraud_rules.failed_otp_attempts', 3)
        
        if not otp_verified:
            if customer_id not in self.failed_otp_attempts:
                self.failed_otp_attempts[customer_id] = {'count': 0, 'timestamp': datetime.utcnow()}
            
            self.failed_otp_attempts[customer_id]['count'] += 1
            
            if self.failed_otp_attempts[customer_id]['count'] >= max_attempts:
                return True, 0.8
        else:
            # Reset on successful verification
            if customer_id in self.failed_otp_attempts:
                self.failed_otp_attempts[customer_id]['count'] = 0
        
        return False, 0.0
    
    def check_velocity_attacks(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check for high-frequency transactions (velocity attack)
        Returns: (is_velocity_attack, risk_score)
        """
        customer_id = transaction['customer_id']
        timestamp = datetime.fromisoformat(transaction['timestamp'])
        window_seconds = self.config.get('fraud_rules.high_frequency_window_seconds', 600)
        max_transactions = self.config.get('fraud_rules.high_frequency_withdrawal_count', 5)
        
        if customer_id not in self.customer_transaction_history:
            self.customer_transaction_history[customer_id] = []
        
        # Remove old transactions outside window
        cutoff_time = timestamp - timedelta(seconds=window_seconds)
        self.customer_transaction_history[customer_id] = [
            t for t in self.customer_transaction_history[customer_id]
            if datetime.fromisoformat(t['timestamp']) > cutoff_time
        ]
        
        self.customer_transaction_history[customer_id].append(transaction)
        
        count = len(self.customer_transaction_history[customer_id])
        if count > max_transactions:
            risk_score = min(1.0, (count - max_transactions) / max_transactions)
            return True, risk_score
        
        return False, 0.0
    
    def check_unusual_location(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check if transaction location is unusual for this customer
        Returns: (is_unusual, risk_score)
        """
        customer_id = transaction['customer_id']
        location = f"{transaction.get('city', '')},{transaction.get('country', '')}"
        
        if customer_id not in self.customer_location_history:
            self.customer_location_history[customer_id] = {}
        
        if location not in self.customer_location_history[customer_id]:
            self.customer_location_history[customer_id][location] = 0
        
        self.customer_location_history[customer_id][location] += 1
        
        # If location appears for first time, it's unusual but not necessarily fraud
        if self.customer_location_history[customer_id][location] == 1:
            return True, 0.3
        
        return False, 0.0
    
    def check_new_device(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check if transaction uses a new device
        Returns: (is_new_device, risk_score)
        """
        customer_id = transaction['customer_id']
        device = transaction.get('device', 'unknown')
        
        if customer_id not in self.customer_device_history:
            self.customer_device_history[customer_id] = set()
        
        if device not in self.customer_device_history[customer_id]:
            self.customer_device_history[customer_id].add(device)
            return True, 0.2  # New device is a weak indicator
        
        return False, 0.0
    
    def check_geovelocity(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check if geographic velocity is impossible (location change too fast)
        Returns: (is_geovelocity_fraud, risk_score)
        """
        customer_id = transaction['customer_id']
        current_location = (transaction.get('latitude'), transaction.get('longitude'))
        current_timestamp = datetime.fromisoformat(transaction['timestamp'])
        
        if customer_id not in self.customer_location_history:
            return False, 0.0
        
        # This would require previous transaction data - simplified for demo
        return False, 0.0
    
    def check_ip_blacklist(self, transaction: Dict) -> Tuple[bool, float]:
        """
        Check if IP address is blacklisted
        Returns: (is_blacklisted, risk_score)
        """
        ip_address = transaction.get('ip_address', '')
        
        if ip_address in self.ip_blacklist:
            return True, 1.0
        
        return False, 0.0
    
    def calculate_risk_score(self, transaction: Dict) -> float:
        """
        Calculate overall fraud risk score (0-1)
        Combines multiple rule-based detections
        """
        scores = []
        
        # Check each rule
        is_amount_anom, score = self.check_amount_anomaly(transaction)
        if is_amount_anom:
            scores.append(score)
        
        is_otp_fail, score = self.check_failed_otp_attempts(transaction)
        if is_otp_fail:
            scores.append(score)
        
        is_velocity, score = self.check_velocity_attacks(transaction)
        if is_velocity:
            scores.append(score)
        
        is_unusual_loc, score = self.check_unusual_location(transaction)
        if is_unusual_loc:
            scores.append(score)
        
        is_new_device, score = self.check_new_device(transaction)
        if is_new_device:
            scores.append(score)
        
        is_blacklisted, score = self.check_ip_blacklist(transaction)
        if is_blacklisted:
            scores.append(score)
        
        # Average the scores (weighted could be better)
        if scores:
            return min(1.0, sum(scores) / len(scores))
        
        return 0.0
    
    def get_fraud_rules_triggered(self, transaction: Dict) -> List[str]:
        """Get list of fraud rules that were triggered"""
        triggered_rules = []
        
        if self.check_amount_anomaly(transaction)[0]:
            triggered_rules.append("AMOUNT_ANOMALY")
        if self.check_failed_otp_attempts(transaction)[0]:
            triggered_rules.append("FAILED_OTP_ATTEMPTS")
        if self.check_velocity_attacks(transaction)[0]:
            triggered_rules.append("VELOCITY_ATTACK")
        if self.check_unusual_location(transaction)[0]:
            triggered_rules.append("UNUSUAL_LOCATION")
        if self.check_new_device(transaction)[0]:
            triggered_rules.append("NEW_DEVICE")
        if self.check_ip_blacklist(transaction)[0]:
            triggered_rules.append("IP_BLACKLISTED")
        
        return triggered_rules
