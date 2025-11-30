"""
Kafka Alert Consumer
Consumes fraud alerts from Kafka and stores them
"""

import json
import logging
from typing import Dict, Callable
from confluent_kafka import Consumer, KafkaError
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FraudAlertConsumer:
    """Consume fraud alerts from Kafka topic"""
    
    def __init__(self, bootstrap_servers: str = 'localhost:9092', 
                 consumer_group: str = 'fraud_detection_group'):
        self.config = {
            'bootstrap.servers': bootstrap_servers,
            'group.id': consumer_group,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True,
        }
        self.consumer = Consumer(self.config)
        self.topic = 'fraud_alerts'
        self.alerts_storage = []
        logger.info(f"Kafka Consumer initialized: {consumer_group}")
    
    def subscribe(self):
        """Subscribe to fraud alerts topic"""
        self.consumer.subscribe([self.topic])
        logger.info(f"Subscribed to topic: {self.topic}")
    
    def consume(self, callback: Callable[[Dict], None] = None, timeout: int = 1):
        """Consume messages from Kafka"""
        try:
            msg = self.consumer.poll(timeout=timeout)
            
            if msg is None:
                return
            
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    logger.debug('End of partition reached')
                else:
                    logger.error(f'Error: {msg.error()}')
                return
            
            # Parse alert
            alert = json.loads(msg.value().decode('utf-8'))
            alert['received_at'] = datetime.utcnow().isoformat()
            
            logger.warning(f"FRAUD ALERT: {alert['transaction_id']} - {alert['risk_score']}")
            
            # Store alert
            self.alerts_storage.append(alert)
            
            # Call callback if provided
            if callback:
                callback(alert)
        
        except Exception as e:
            logger.error(f"Error consuming message: {e}")
    
    def consume_stream(self, callback: Callable[[Dict], None] = None):
        """Continuously consume messages from Kafka"""
        self.subscribe()
        logger.info("Starting alert consumption stream...")
        
        try:
            while True:
                self.consume(callback=callback)
        except KeyboardInterrupt:
            logger.info("Stopping alert consumption...")
        finally:
            self.close()
    
    def close(self):
        """Close the consumer"""
        self.consumer.close()
        logger.info("Consumer closed")
    
    def get_alerts(self):
        """Get all stored alerts"""
        return self.alerts_storage


def main():
    """Consume fraud alerts"""
    
    def alert_handler(alert: Dict):
        """Handle fraud alert"""
        print(f"\n{'='*60}")
        print(f"FRAUD DETECTION ALERT")
        print(f"{'='*60}")
        print(f"Transaction ID: {alert.get('transaction_id')}")
        print(f"Customer ID: {alert.get('customer_id')}")
        print(f"Amount: ${alert.get('amount')}")
        print(f"Risk Score: {alert.get('risk_score'):.2f}")
        print(f"Alert Type: {alert.get('alert_type')}")
        print(f"Timestamp: {alert.get('timestamp')}")
        print(f"{'='*60}\n")
    
    consumer = FraudAlertConsumer(bootstrap_servers='localhost:9092')
    consumer.consume_stream(callback=alert_handler)


if __name__ == "__main__":
    main()
