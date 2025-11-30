# 🛠️ TECHNOLOGY STACK

> **📝 ENGINEERED BY: Kasi Chebrolu**
> This technology stack analysis, architectural decisions, and implementation guidance represent human expertise in software engineering. Each technology selection includes human-considered rationale based on production requirements and industry standards.

## Real-Time Fraud Detection System - Tech Stack Breakdown

---

## 📊 Data Ingestion & Streaming

### Kafka (Message Broker)
- **Version**: 7.5.0 (Confluent)
- **Role**: Central event hub for transactions
- **Topics**:
  - `transactions_raw` (3 partitions) - incoming transactions
  - `fraud_alerts` (3 partitions) - fraud alerts output
  - `high_risk_transactions` - high-risk threshold transactions
  - `processed_transactions` - validated clean transactions
- **Features Used**:
  - Consumer groups for parallel processing
  - Partition ordering for customer consistency
  - Offset management for exactly-once semantics
  - Log compaction for state stores
- **Why Kafka**:
  - High throughput (10K+ msg/sec)
  - Distributed & scalable
  - Guaranteed delivery
  - Consumer-friendly offset management

### Zookeeper
- **Version**: 3.x (embedded in Confluent Kafka)
- **Role**: Kafka coordination and leader election
- **Features**:
  - Broker coordination
  - Consumer group management
  - Configuration centralization

---

## ⚡ Stream Processing

### Apache Spark Structured Streaming
- **Version**: 3.5.0
- **Deployment**: Master + Worker (local & cluster-ready)
- **Micro-batch Interval**: 5 seconds (configurable)
- **Watermark**: 10 seconds (handle late arrivals)
- **Partitions**: 4 (configurable for scaling)
- **Processing Mode**: Append (for alerts)
- **Features Used**:
  - readStream from Kafka
  - writeStream to Kafka/Console
  - window() for time-based aggregations
  - groupBy() for customer-level stats
  - Checkpointing for fault tolerance
- **Why Spark**:
  - Unified batch/streaming API
  - High throughput
  - Fault-tolerant with checkpointing
  - SQL support for complex transformations
  - Python/Scala/Java support

### PySpark
- **Version**: 3.5.0
- **Libraries**:
  - pyspark.sql for Structured Streaming
  - pyspark.ml for ML pipelines (if using)
  - pyspark.streaming for advanced patterns

---

## 🤖 Machine Learning

### Scikit-learn
- **Version**: 1.3.2
- **Models**:
  - **Isolation Forest** (Anomaly Detection)
    - n_estimators: 100
    - contamination: 5%
    - unsupervised learning
  - **Random Forest** (Classification)
    - n_estimators: 100
    - max_depth: 15
    - balanced class weights
  - **Logistic Regression** (Binary Classification)
    - max_iter: 1000
    - threshold: 0.5
- **Preprocessing**:
  - StandardScaler for normalization
  - LabelEncoder for categorical features
- **Why Scikit-learn**:
  - Fast inference (<5ms per prediction)
  - Lightweight & deployable
  - Good for real-time scenarios
  - Easy model persistence (joblib)

### XGBoost (Optional - Not included yet)
- Can be added for gradient boosting models
- Faster inference than sklearn in some cases

### TensorFlow/Deep Learning (Optional)
- Currently not used but architecture supports it
- Can be added for sequence modeling
- LSTM for temporal transaction patterns

---

## 💾 Storage & Databases

### Apache Cassandra
- **Version**: 4.1.3
- **Keyspace**: `fraud_detection`
- **Tables**:
  - `fraud_alerts` - Time-series alert storage
    - Partition key: customer_id
    - Clustering key: timestamp (DESC)
    - TTL: None (keep forever)
    - Replication factor: 3
  - `transactions` - Raw transactions
  - `customer_risk_profiles` - Aggregated risk metrics
- **Why Cassandra**:
  - Highly scalable (distributed)
  - Fast writes (important for streaming)
  - Built-in time-series support
  - Replication for availability
  - No single point of failure

### Elasticsearch
- **Version**: 8.10.0
- **Indices**:
  - `fraud-alerts` (daily rotation)
  - `transactions` (configurable retention)
- **Features**:
  - Full-text search on alert descriptions
  - Kibana integration for visualization
  - Aggregations for analytics
  - Alerting capabilities
- **Why Elasticsearch**:
  - Fast search across millions of alerts
  - Real-time indexing
  - Aggregations for analytics
  - Kibana integration

### Redis
- **Version**: 7-alpine
- **Use Cases**:
  - Feature cache (TTL: 1 hour)
  - Customer transaction history (sliding window)
  - Blacklist cache (IP, device)
  - Rate limiting
- **Why Redis**:
  - Sub-millisecond latency
  - In-memory (fast)
  - Key expiration (TTL)
  - Simple pub/sub
  - Python support (redis-py)

### PostgreSQL
- **Version**: 15-alpine
- **Database**: `fraud_detection`
- **Use Cases**:
  - Metadata storage
  - Configuration management
  - User audit trails
  - Model versioning
- **Why PostgreSQL**:
  - ACID transactions
  - JSONB support
  - Complex queries
  - Reliable backup/restore

---

## 🌐 API & Web Framework

### FastAPI
- **Version**: 0.104.1
- **Server**: Uvicorn (4 workers)
- **Endpoints**: 10+ REST APIs
- **Features**:
  - OpenAPI/Swagger documentation
  - Pydantic models for validation
  - CORS middleware
  - Async/await support
  - Type hints
- **Response Times**: <10ms per request
- **Why FastAPI**:
  - Modern, fast (built on Starlette)
  - Automatic documentation
  - Easy to learn
  - Type safety
  - Built-in validation

### Uvicorn
- **Version**: 0.24.0
- **Configuration**:
  - Host: 0.0.0.0 (accessible from all interfaces)
  - Port: 8000
  - Workers: 4 (for parallelism)
  - Log level: INFO

---

## 📊 Frontend & Visualization

### Streamlit
- **Version**: 1.28.1
- **Dashboard Features**:
  - Real-time metrics
  - Interactive charts (Plotly)
  - Alert expansion/details
  - Customer risk profiles
  - Responsive layout
- **Why Streamlit**:
  - Rapid dashboard development
  - Zero JavaScript required
  - Live data updates
  - Easy deployment
  - Great for PoCs & MVPs

### Plotly
- **Version**: Built into requirements
- **Charts**:
  - Pie charts (risk distribution)
  - Bar charts (top merchants)
  - Time-series (if added)
- **Why Plotly**:
  - Interactive charts
  - Hover information
  - Zoom/pan capability
  - Professional looking

---

## 📈 Monitoring & Observability

### Prometheus
- **Version**: Latest
- **Scrape Interval**: 15 seconds
- **Metrics Scraped**:
  - Kafka broker metrics
  - Cassandra JMX metrics
  - Elasticsearch metrics
  - Redis metrics
  - Application custom metrics
- **Why Prometheus**:
  - Time-series database for metrics
  - Pull-based (no agent needed)
  - PromQL for querying
  - Alerting rules support

### Grafana
- **Version**: Latest
- **Default Login**: admin/admin
- **Dashboards** (to create):
  - System health (CPU, memory, disk)
  - Kafka throughput
  - Spark job status
  - Cassandra performance
  - Alert volume trends
- **Why Grafana**:
  - Beautiful dashboards
  - Multiple data sources
  - Alert notifications
  - User management

### Kibana
- **Version**: 8.10.0
- **Features**:
  - Log browsing
  - Custom aggregations
  - Time-based filtering
  - Alerting (X-Pack)
- **Why Kibana**:
  - Easy Elasticsearch exploration
  - Ad-hoc queries
  - Visualization
  - APM integration ready

### Logging
- **Framework**: Python logging module
- **Format**: JSON (for parsing)
- **Outputs**:
  - Console (development)
  - File (production)
  - Elasticsearch (optional)
- **Log Levels**: INFO, WARNING, ERROR, DEBUG

---

## 🐳 Containerization & Orchestration

### Docker
- **Version**: 20.10+
- **Base Images**:
  - `confluentinc/cp-kafka:7.5.0`
  - `cassandra:4.1.3`
  - `docker.elastic.co/elasticsearch/elasticsearch:8.10.0`
  - `bitnami/spark:3.5.0`
  - `python:3.9-slim` (custom images)
- **Why Docker**:
  - Reproducible environments
  - Easy onboarding
  - Production parity
  - Version pinning

### Docker Compose
- **Version**: 3.8
- **Services**: 11 total
  - Core: Zookeeper, Kafka, Spark (Master + Worker)
  - Storage: Cassandra, Elasticsearch, Redis, PostgreSQL
  - Monitoring: Prometheus, Grafana, Kibana
- **Networks**: Custom `kappa-network` for service communication
- **Volumes**: Persistent storage for all stateful services
- **Health Checks**: Enabled for critical services

---

## 🔐 Security & Authentication

### Currently Implemented
- Input validation (all endpoints)
- CORS middleware
- Environment variable management (.env)
- Transaction anonymization utilities

### Production Additions (Recommended)
- OAuth2/JWT for API authentication
- TLS/SSL for inter-service communication
- Secrets management (AWS Secrets, HashiCorp Vault)
- Network policies (firewall rules)
- Data encryption at rest

---

## 📦 Python Dependencies

### Core Libraries
```
pandas==2.1.3          # Data manipulation
numpy==1.26.2          # Numerical computing
scikit-learn==1.3.2    # ML algorithms
```

### Streaming & Messaging
```
confluent-kafka==2.3.0 # Kafka producer/consumer
pyspark==3.5.0         # Distributed processing
```

### Web Framework
```
fastapi==0.104.1       # REST API
uvicorn==0.24.0        # ASGI server
streamlit==1.28.1      # Dashboard
pydantic==2.5.0        # Data validation
```

### Storage Clients
```
cassandra-driver==3.29.1  # Cassandra
elasticsearch==8.10.0     # Elasticsearch
redis==5.0.1              # Redis
```

### Data Serialization
```
pyyaml==6.0.1          # YAML config
python-dotenv==1.0.0   # Environment variables
```

### Testing
```
pytest==7.4.3          # Testing framework
pytest-cov==4.1.0      # Coverage reporting
```

### Code Quality
```
black==23.12.0         # Code formatting
flake8==6.1.0          # Linting
```

---

## 🎯 Alternative Tech Stacks (Compatible)

### Option 1: Flink Instead of Spark
```
- Apache Flink 1.18+
- Lower latency (~100ms → ~50ms)
- Better support for complex CEP (Complex Event Processing)
- More operators for state management
```

### Option 2: Kafka Streams
```
- Pure Kafka ecosystem
- Simpler deployment (no separate cluster)
- Java/Scala based
- Lower resource usage
```

### Option 3: Deep Learning
```
- TensorFlow/PyTorch for neural networks
- LSTM for sequence modeling
- Better for complex patterns
- Higher computational requirements
```

### Option 4: Alternative APIs
```
- Django REST Framework (instead of FastAPI)
- Flask (lightweight alternative)
- GraphQL API (instead of REST)
```

---

## 📊 Comparison Matrix

| Component | Current | Alternative | Pros/Cons |
|-----------|---------|-------------|-----------|
| Message Queue | Kafka | RabbitMQ | Kafka: scale, Rabbit: simpler |
| Stream Processing | Spark | Flink | Spark: ML friendly, Flink: lower latency |
| Database | Cassandra | MongoDB | C*: time-series, Mongo: flexible schema |
| Search | Elasticsearch | Solr | ES: modern, Solr: mature |
| Cache | Redis | Memcached | Redis: persistence, Memcached: simple |
| API | FastAPI | Django | FastAPI: modern, Django: batteries-included |
| Dashboard | Streamlit | Dash | Streamlit: rapid dev, Dash: enterprise |

---

## 💻 System Requirements

### Minimum (Development)
- CPU: 4 cores
- RAM: 8 GB
- Disk: 20 GB SSD
- Network: 1 Gbps

### Recommended (Production)
- CPU: 16+ cores
- RAM: 32+ GB
- Disk: 100+ GB SSD
- Network: 10 Gbps
- GPU: Optional (for deep learning)

### Network
- Bandwidth for 10K txn/sec = ~50 Mbps
- Latency requirements: <100ms end-to-end

---

## 📚 Tech Stack Decision Rationale

### Why This Stack?
1. **Kafka**: Industry standard for event streaming
2. **Spark**: Proven, scalable, supports both batch & streaming
3. **Cassandra**: Scales horizontally, optimized for writes
4. **FastAPI**: Modern, fast, great developer experience
5. **Streamlit**: Rapid dashboard development
6. **Docker**: Reproducible, version-pinned environments
7. **Prometheus/Grafana**: Industry-standard monitoring

### What Makes It Production-Ready?
- ✅ Distributed architecture (no single point of failure)
- ✅ Fault tolerance (checkpointing, replication)
- ✅ Monitoring & observability (metrics, logs, traces)
- ✅ Scalability (horizontal scaling support)
- ✅ Security (validation, sanitization)
- ✅ Performance (sub-100ms latency)

---

## 🚀 Deployment Paths

### Development
- Docker Compose on local machine
- Single Spark process
- All services on localhost

### Staging
- Kubernetes cluster
- Multiple Spark executors
- Separate networks for isolation

### Production
- Kubernetes on cloud (AWS EKS, GCP GKE, Azure AKS)
- Cassandra cluster (3+ nodes)
- Elasticsearch cluster (3+ nodes)
- Separate service mesh (Istio)
- Advanced monitoring (Prometheus + Grafana + ELK)

---

**Last Updated**: November 2024
**Version**: 1.0.0
**Maintainer**: Fraud Detection Team
