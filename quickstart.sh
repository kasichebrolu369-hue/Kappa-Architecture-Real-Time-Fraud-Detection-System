#!/bin/bash
# Quick Start Script for Kappa Fraud Detection System

set -e

echo "=================================================="
echo "Kappa Fraud Detection System - Quick Start"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Docker
echo -e "${YELLOW}Checking Docker installation...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker not found! Please install Docker.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker found${NC}"

# Check Docker Compose
echo -e "${YELLOW}Checking Docker Compose installation...${NC}"
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Docker Compose not found! Please install Docker Compose.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose found${NC}"

# Check Python
echo -e "${YELLOW}Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python3 not found! Please install Python 3.9+${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"

# Start services
echo -e "\n${YELLOW}Starting Docker services...${NC}"
cd docker
docker-compose up -d

# Wait for services to be ready
echo -e "${YELLOW}Waiting for services to be healthy...${NC}"
sleep 15

# Check Kafka
echo -e "${YELLOW}Creating Kafka topics...${NC}"
docker exec kafka kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --topic transactions_raw \
  --partitions 3 \
  --replication-factor 1 \
  --if-not-exists 2>/dev/null || true

docker exec kafka kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --topic fraud_alerts \
  --partitions 3 \
  --replication-factor 1 \
  --if-not-exists 2>/dev/null || true

echo -e "${GREEN}✓ Kafka topics created${NC}"

# Initialize Cassandra schema
echo -e "${YELLOW}Initializing Cassandra schema...${NC}"
sleep 10
docker exec cassandra cqlsh -u cassandra -p cassandra < cassandra-schema.sql 2>/dev/null || echo "Cassandra schema might already exist"
echo -e "${GREEN}✓ Cassandra ready${NC}"

cd ..

# Install Python dependencies
echo -e "\n${YELLOW}Installing Python dependencies...${NC}"
python3 -m pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Print access information
echo -e "\n${GREEN}=================================================="
echo "Services are ready!"
echo "==================================================${NC}\n"

echo "📊 Streamlit Dashboard:"
echo "   http://localhost:8501"

echo "\n📚 FastAPI Documentation:"
echo "   http://localhost:8000/docs"

echo "\n🔍 Kibana (Elasticsearch):"
echo "   http://localhost:5601"

echo "\n📈 Grafana:"
echo "   http://localhost:3000"
echo "   Username: admin, Password: admin"

echo "\n🔥 Spark Master:"
echo "   http://localhost:8080"

echo "\n⚙️ Prometheus:"
echo "   http://localhost:9090"

echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Start transaction producer:     python src/kafka_producer/transaction_producer.py"
echo "2. Start Spark pipeline:            spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 src/streaming/spark_pipeline.py"
echo "3. Start FastAPI:                   uvicorn src.api.fraud_api:app --reload"
echo "4. Open dashboard:                  streamlit run src/dashboard/dashboard.py"

echo -e "\n${YELLOW}To stop all services:${NC}"
echo "cd docker && docker-compose down"

echo -e "\n${GREEN}Enjoy! 🚀${NC}\n"
