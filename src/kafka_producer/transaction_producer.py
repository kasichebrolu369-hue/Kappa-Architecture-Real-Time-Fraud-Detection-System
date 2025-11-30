"""
Kafka Transaction Producer
Generates synthetic transactions and sends them to Kafka topic
"""

import json
import logging
import random
from datetime import datetime
from typing import Dict, List
from confluent_kafka import Producer
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TransactionGenerator:
    """Generate realistic synthetic transactions"""
    
    DEVICES = ['iPhone', 'Android', 'Desktop', 'Tablet', 'MacBook']
    LOCATIONS = [
        {'city': 'New York', 'country': 'USA', 'lat': 40.7128, 'lon': -74.0060},
        {'city': 'Los Angeles', 'country': 'USA', 'lat': 34.0522, 'lon': -118.2437},
        {'city': 'London', 'country': 'UK', 'lat': 51.5074, 'lon': -0.1278},
        {'city': 'Tokyo', 'country': 'Japan', 'lat': 35.6762, 'lon': 139.6503},
        {'city': 'Dubai', 'country': 'UAE', 'lat': 25.2048, 'lon': 55.2708},
        {'city': 'Singapore', 'country': 'Singapore', 'lat': 1.3521, 'lon': 103.8198},
    ]
    
    MERCHANTS = [
        'Amazon', 'Walmart', 'Target', 'Best Buy', 'Starbucks',
        'McDonald\'s', 'Uber', 'Lyft', 'Netflix', 'Spotify'
    ]
    
    @staticmethod
    def generate_transaction(customer_id: str = None, is_fraud: bool = False) -> Dict:
        """Generate a synthetic transaction"""
        if customer_id is None:
            customer_id = f"CUST_{random.randint(1000, 9999)}"
        
        location = random.choice(TransactionGenerator.LOCATIONS)
        
        # Generate amount - fraud transactions tend to be higher
        if is_fraud:
            amount = round(random.uniform(3000, 10000), 2)
        else:
            amount = round(random.uniform(10, 500), 2)
        
        transaction = {
            'transaction_id': str(uuid.uuid4()),
            'customer_id': customer_id,
            'amount': amount,
            'currency': 'USD',
            'merchant': random.choice(TransactionGenerator.MERCHANTS),
            'merchant_category': random.choice(['Retail', 'Food', 'Travel', 'Entertainment', 'Utilities']),
            'device': random.choice(TransactionGenerator.DEVICES),
            'ip_address': f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}",
            'location': location['city'],
            'country': location['country'],
            'latitude': location['lat'],
            'longitude': location['lon'],
            'timestamp': datetime.utcnow().isoformat(),
            'transaction_type': random.choice(['purchase', 'withdrawal', 'transfer', 'payment']),
            'success': not is_fraud,
            'otp_verified': random.choice([True, False]) if not is_fraud else False,
            'is_fraud': is_fraud,
        }
        
        return transaction


class KafkaTransactionProducer:
    """Produce transactions to Kafka topic"""
    
    def __init__(self, bootstrap_servers: str = 'localhost:9092'):
        self.producer = Producer({'bootstrap.servers': bootstrap_servers})
        self.topic = 'transactions_raw'
        logger.info(f"Kafka Producer initialized with bootstrap servers: {bootstrap_servers}")
    
    def produce_transaction(self, transaction: Dict) -> None:
        """Send a transaction to Kafka"""
        try:
            self.producer.produce(
                topic=self.topic,
                key=transaction['customer_id'].encode('utf-8'),
                value=json.dumps(transaction).encode('utf-8'),
                callback=self._delivery_report
            )
            self.producer.poll(0)  # Non-blocking poll
        except Exception as e:
            logger.error(f"Error producing transaction: {e}")
    
    def produce_batch(self, transactions: List[Dict]) -> None:
        """Send multiple transactions to Kafka"""
        for transaction in transactions:
            self.produce_transaction(transaction)
        self.producer.flush()  # Wait for all messages to be delivered
    
    def _delivery_report(self, err, msg):
        """Callback for delivery reports"""
        if err is not None:
            logger.error(f'Message delivery failed: {err}')
        else:
            logger.debug(f'Message delivered to {msg.topic()} [{msg.partition()}]')
    
    def close(self):
        """Close the producer"""
        self.producer.flush()
        logger.info("Producer closed")


def main():
    """Simulate transaction stream"""
    producer = KafkaTransactionProducer(bootstrap_servers='localhost:9092')
    
    try:
        logger.info("Starting transaction generation...")
        customer_ids = [f"CUST_{i:05d}" for i in range(1, 101)]
        
        while True:
            # Generate normal transactions (90%)
            if random.random() > 0.1:
                customer_id = random.choice(customer_ids)
                transaction = TransactionGenerator.generate_transaction(customer_id, is_fraud=False)
            # Generate fraud transactions (10%)
            else:
                customer_id = random.choice(customer_ids)
                transaction = TransactionGenerator.generate_transaction(customer_id, is_fraud=True)
            
            producer.produce_transaction(transaction)
            logger.info(f"Produced transaction: {transaction['transaction_id']}")
    
    except KeyboardInterrupt:
        logger.info("Stopping transaction generation...")
        producer.close()


if __name__ == "__main__":
    main()
