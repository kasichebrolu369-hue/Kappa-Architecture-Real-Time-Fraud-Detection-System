# 🏗️ Kappa Architecture: Real-Time Fraud Detection System

> **📝 ENGINEERED BY: Kasi Chebrolu**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Spark 3.5.0](https://img.shields.io/badge/spark-3.5.0-red.svg)](https://spark.apache.org/)
[![Kafka](https://img.shields.io/badge/kafka-7.5.0-black.svg)](https://kafka.apache.org/)

## 📋 Project Overview

A production-grade **Kappa Architecture** implementation for real-time fraud detection in banking and FinTech platforms. This system processes high-volume transaction streams through a single, scalable pipeline with no batch layer.

### Key Features

✨ **Real-Time Processing**: Process transactions in milliseconds
🤖 **ML-Powered Detection**: Ensemble of Isolation Forest, Random Forest, and Logistic Regression
📊 **Live Dashboard**: Streamlit-based monitoring interface
🔌 **REST API**: FastAPI backend for integration
💾 **Multiple Storage**: Cassandra for alerts, Elasticsearch for search
🐳 **Container Ready**: Complete Docker Compose setup
📈 **Scalable**: Distributed Spark processing on Kubernetes-ready infrastructure

---

## 🏛️ Architecture

### Kappa Pipeline (Single Streaming Path)

```
Transaction Source → Kafka Topic → Spark Streaming
                                        ↓
                            Fraud Detection Rules Engine
                            + ML Model Inference
                                        ↓
                           ┌────────────┴────────────┐
                           ↓                         ↓
                      Fraud Alerts              Clean Transactions
                           ↓                         ↓
                    Cassandra/ES           HBase/Parquet/Kafka
                           ↓                         ↓
                      API Layer              Downstream Services
                           ↓
                      Dashboard & Alerts
```

### Data Flow

1. **Ingestion**: Transactions arrive via Kafka topic `transactions_raw`
2. **Enhancement**: Spark Streaming enriches transactions with features
3. **Detection**: Real-time rules + ML models identify fraud
4. **Alerting**: Fraud alerts published to `fraud_alerts` topic
5. **Storage**: Alerts persisted in Cassandra/Elasticsearch
6. **Visualization**: Dashboard aggregates and displays alerts

### Reprocessing (Kappa Advantage)

No separate batch layer needed! Simply replay Kafka topic:
```bash
# Reprocess all historical data through the same streaming pipeline
kafkacat -C -b kafka:9092 -t transactions_raw | 
kafka-console-producer --broker-list kafka:9092 --topic transactions_raw
```

---

## 🗂️ Project Structure

```
kappa-fraud-detection/
├── config/
│   ├── config.yaml                 # Main configuration file
│   └── config.py                   # Configuration loader
├── src/
│   ├── kafka_producer/
│   │   └── transaction_producer.py # Synthetic transaction generator
│   ├── kafka_consumer/
│   │   └── fraud_alert_consumer.py # Alert consumption & storage
│   ├── streaming/
│   │   ├── spark_pipeline.py       # Spark Structured Streaming
│   │   └── fraud_rules_engine.py   # Rule-based detection logic
│   ├── models/
│   │   └── fraud_detection_models.py # ML models (Ensemble)
│   ├── api/
│   │   └── fraud_api.py            # FastAPI backend
│   └── dashboard/
│       └── dashboard.py            # Streamlit dashboard
├── docker/
│   ├── docker-compose.yml          # Full stack orchestration
│   ├── prometheus.yml              # Monitoring config
│   ├── cassandra-schema.sql        # Database schema
│   └── cassandra-init.cql          # Initialization script
├── data/
│   └── sample/                     # Sample datasets
├── tests/
│   └── test_models.py              # Unit tests
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables
└── README.md                       # This file
```

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose 20.10+
- Python 3.9+
- 8GB RAM minimum
- Ports: 2181, 9092, 9042, 8000, 8501, 3000, 9090 (free)

### 1. Clone & Setup

```bash
cd kappa-fraud-detection
pip install -r requirements.txt
```

### 2. Start Infrastructure

```bash
cd docker
docker-compose up -d

# Check status
docker-compose ps
```

Wait for all services to be healthy (2-3 minutes):
```bash
docker-compose logs -f cassandra  # Should see "ready to serve"
```

### 3. Initialize Cassandra Schema

```bash
docker exec cassandra cqlsh -u cassandra -p cassandra \
  -f /docker-entrypoint-initdb.d/cassandra-schema.sql
```

### 4. Create Kafka Topics

```bash
docker exec kafka kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --topic transactions_raw \
  --partitions 3 \
  --replication-factor 1

docker exec kafka kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --topic fraud_alerts \
  --partitions 3 \
  --replication-factor 1
```

### 5. Run Components

**Terminal 1 - Transaction Producer** (Kafka → Raw Transactions):
```bash
python src/kafka_producer/transaction_producer.py
```

**Terminal 2 - Spark Streaming Pipeline**:
```bash
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  src/streaming/spark_pipeline.py
```

**Terminal 3 - FastAPI Backend** (API Port 8000):
```bash
python -m uvicorn src.api.fraud_api:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 4 - Streamlit Dashboard** (Dashboard Port 8501):
```bash
streamlit run src/dashboard/dashboard.py
```

**Terminal 5 - Alert Consumer** (Optional):
```bash
python src/kafka_consumer/fraud_alert_consumer.py
```

### 6. Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| Streamlit Dashboard | http://localhost:8501 | - |
| FastAPI Docs | http://localhost:8000/docs | - |
| Kibana | http://localhost:5601 | elastic/elastic |
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| Spark Master | http://localhost:8080 | - |

---

## 📊 Fraud Detection Rules

### Rule-Based Detection

1. **Amount Anomaly**: Transaction > $5,000
2. **Failed OTP**: 3+ failed OTP attempts in 5 minutes
3. **Velocity Attack**: 5+ transactions in 10 minutes
4. **Unusual Location**: First transaction from new location
5. **New Device**: Transaction from new device
6. **IP Blacklist**: Transaction from blacklisted IP

### ML Model Ensemble

Combines three models for robust detection:
- **Isolation Forest** (30%): Anomaly detection
- **Random Forest** (40%): Pattern recognition
- **Logistic Regression** (30%): Linear decision boundary

Final fraud score = weighted average (range: 0-1)
- **Alert threshold**: Score > 0.5

---

## 🔧 Configuration

Edit `config/config.yaml`:

```yaml
kafka:
  bootstrap_servers: "kafka:9092"
  topics:
    transactions_input: "transactions_raw"
    fraud_alerts: "fraud_alerts"

fraud_rules:
  amount_anomaly_threshold: 5000
  failed_otp_attempts: 3
  high_frequency_withdrawal_count: 5

models:
  isolation_forest:
    contamination: 0.05
  random_forest:
    n_estimators: 100
```

---

## 📡 API Endpoints

### Dashboard Summary
```bash
GET /dashboard/summary
# Returns: total_alerts, alerts_last_hour, high_risk_alerts, etc.
```

### Get Alerts
```bash
GET /alerts?limit=50&risk_threshold=0.5&customer_id=CUST_0001
# Returns: List of fraud alerts with optional filtering
```

### Get Alert Details
```bash
GET /alerts/{alert_id}
```

### Customer Risk Profile
```bash
GET /customers/{customer_id}/risk?days=7
# Returns: risk_level, average_risk_score, alerts_count
```

### Statistics
```bash
GET /statistics?hours=24
# Returns: alert distribution, top merchants, top customers
```

### Health Check
```bash
GET /health
```

---

## 🎯 Performance Metrics

### Expected Performance

| Metric | Value |
|--------|-------|
| End-to-End Latency | < 100ms |
| Throughput | 10K+ txn/sec |
| Model Inference | 1-5ms per transaction |
| Alert Detection Rate | 95%+ (depends on threshold) |
| False Positive Rate | 1-3% |

### Monitoring

- **Prometheus**: Scrapes metrics from all components
- **Grafana**: Pre-built dashboards for system monitoring
- **Streamlit**: Application-level metrics and alerts

---

## 🧪 Testing

### Run Unit Tests

```bash
pytest tests/ -v
pytest tests/ -v --cov=src  # With coverage
```

### Test Specific Module

```bash
pytest tests/test_models.py -v
pytest tests/test_fraud_rules.py::test_velocity_attack -v
```

### Integration Test

```bash
# Send test transaction through full pipeline
python -c "
from src.kafka_producer.transaction_producer import TransactionGenerator, KafkaTransactionProducer
producer = KafkaTransactionProducer()
txn = TransactionGenerator.generate_transaction(is_fraud=True)
producer.produce_transaction(txn)
"
```

---

## 🔐 Security Considerations

- ✅ Sanitize all inputs (SQL injection, XSS prevention)
- ✅ Use TLS for Kafka/Elasticsearch in production
- ✅ Implement authentication for API endpoints
- ✅ Encrypt sensitive data in transit and at rest
- ✅ Implement rate limiting on API
- ✅ Use secrets management (AWS Secrets Manager, HashiCorp Vault)
- ✅ Regular security audits and dependency updates

---

## 📈 Scaling to Production

### Kubernetes Deployment

```yaml
# Deploy Spark on K8s
spark-submit --master k8s://https://<k8s-host>:6443 \
  --deploy-mode cluster \
  src/streaming/spark_pipeline.py
```

### Multi-Node Kafka

```yaml
# docker-compose.yml - Add multiple brokers
kafka2:
  image: confluentinc/cp-kafka:7.5.0
  depends_on: [zookeeper]
  environment:
    KAFKA_BROKER_ID: 2
    KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
```

### Cassandra Cluster

```yaml
cassandra:
  command: cassandra -Dcassandra.seeds=cassandra1
  # Add cassandra2, cassandra3 nodes
```

### Model Serving

```bash
# Model Registry (MLflow)
mlflow models serve -m models:/fraud_model/1

# Batch Prediction (if needed)
spark-submit --class com.example.BatchPredictor \
  --jars spark-models.jar batch_predictor.jar
```

---

## 🛠️ Troubleshooting

### Kafka Connection Issues
```bash
# Test Kafka connectivity
kafkacat -b localhost:9092 -L

# Check topic
docker exec kafka kafka-topics --list --bootstrap-server kafka:9092
```

### Spark Streaming Not Starting
```bash
# Check master logs
docker logs spark-master

# Verify Spark connectivity
spark-shell --master spark://localhost:7077
```

### Cassandra Connection Failed
```bash
# Check Cassandra status
docker exec cassandra nodetool status

# Connect manually
docker exec cassandra cqlsh -u cassandra -p cassandra
```

### No Alerts Generated
```bash
# Verify transactions are being produced
kafkacat -C -b kafka:9092 -t transactions_raw -n 5

# Check Spark streaming processing
curl http://localhost:8080/api/v1/applications
```

---

## 📚 Advanced Topics

### Custom Fraud Rules

Edit `src/streaming/fraud_rules_engine.py`:
```python
def check_custom_rule(self, transaction: Dict) -> Tuple[bool, float]:
    # Your custom logic here
    return is_fraud, risk_score
```

### Model Retraining

```bash
python -c "
from src.models.fraud_detection_models import EnsembleModel
import pandas as pd

# Load new training data
X_train = pd.read_csv('data/training_data.csv')
y_train = pd.read_csv('data/labels.csv')

# Train
model = EnsembleModel()
model.train(X_train, y_train)
model.save('models/v2')
"
```

### Adding New Data Source

Extend `transaction_producer.py` to read from:
- REST API
- CSV file
- Database
- Message queue (RabbitMQ, etc.)

---

## 📖 Documentation

- [Spark Structured Streaming Guide](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html)
- [Kafka Documentation](https://kafka.apache.org/documentation/)
- [Cassandra Documentation](https://cassandra.apache.org/doc/latest/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)
- [Streamlit Docs](https://docs.streamlit.io/)

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 👨‍💼 Author

Built with ❤️ for real-time fraud detection.

**Questions?** Open an issue or contact support.

---

## 🙌 Acknowledgments

- Apache Kafka, Spark, and Cassandra communities
- Scikit-learn for ML algorithms
- Streamlit and FastAPI frameworks

---

**Last Updated**: November 2024
**Version**: 1.0.0
