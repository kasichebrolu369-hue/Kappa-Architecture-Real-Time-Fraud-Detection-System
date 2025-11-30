@echo off
REM Quick Start Script for Kappa Fraud Detection System (Windows)
REM Author: Fraud Detection Team
REM Version: 1.0

setlocal enabledelayedexpansion

cls
echo.
echo ==================================================
echo Kappa Fraud Detection System - Quick Start
echo ==================================================
echo.

REM Check if Docker is installed
echo Checking Docker installation...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed or not in PATH
    echo Please install Docker Desktop from: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)
echo ^[OK^] Docker found

REM Check if Docker Compose is installed
echo Checking Docker Compose installation...
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Compose is not installed
    echo Please update Docker Desktop to include Docker Compose
    pause
    exit /b 1
)
echo ^[OK^] Docker Compose found

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed
    echo Please install Python 3.9+ from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ^[OK^] Python found

REM Start Docker services
echo.
echo Starting Docker services...
cd docker
docker-compose up -d

if errorlevel 1 (
    echo ERROR: Failed to start Docker services
    pause
    exit /b 1
)

echo ^[OK^] Docker services started

REM Wait for services
echo.
echo Waiting for services to be healthy (30 seconds)...
timeout /t 30 /nobreak

REM Create Kafka topics
echo.
echo Creating Kafka topics...
docker exec kafka kafka-topics --create ^
  --bootstrap-server localhost:9092 ^
  --topic transactions_raw ^
  --partitions 3 ^
  --replication-factor 1 ^
  --if-not-exists >nul 2>&1

docker exec kafka kafka-topics --create ^
  --bootstrap-server localhost:9092 ^
  --topic fraud_alerts ^
  --partitions 3 ^
  --replication-factor 1 ^
  --if-not-exists >nul 2>&1

echo ^[OK^] Kafka topics created

REM Initialize Cassandra
echo.
echo Initializing Cassandra schema (waiting 10 seconds)...
timeout /t 10 /nobreak

docker exec cassandra cqlsh -u cassandra -p cassandra < cassandra-schema.sql >nul 2>&1
if errorlevel 1 (
    echo WARNING: Cassandra schema initialization had issues (might already exist)
) else (
    echo ^[OK^] Cassandra schema initialized
)

REM Install Python dependencies
cd ..
echo.
echo Installing Python dependencies...
python -m pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo WARNING: Some pip packages may have failed to install
) else (
    echo ^[OK^] Dependencies installed
)

REM Print access information
cls
echo.
echo ==================================================
echo     Services are ready!
echo ==================================================
echo.
echo *** Web Interfaces ***
echo.
echo [1] Streamlit Dashboard (http://localhost:8501)
echo     Real-time fraud monitoring and alerts
echo.
echo [2] FastAPI Documentation (http://localhost:8000/docs)
echo     Interactive API documentation
echo.
echo [3] Grafana (http://localhost:3000)
echo     System monitoring and metrics
echo     Username: admin  Password: admin
echo.
echo [4] Prometheus (http://localhost:9090)
echo     Metrics and time-series data
echo.
echo [5] Kibana (http://localhost:5601)
echo     Elasticsearch logs and analytics
echo.
echo [6] Spark Master (http://localhost:8080)
echo     Distributed processing cluster
echo.
echo *** Next Steps ***
echo.
echo Open 5 PowerShell/CMD windows and run these commands:
echo.
echo Terminal 1 (Transaction Producer):
echo   python src/kafka_producer/transaction_producer.py
echo.
echo Terminal 2 (Spark Streaming):
echo   spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 src/streaming/spark_pipeline.py
echo.
echo Terminal 3 (FastAPI Backend):
echo   python -m uvicorn src.api.fraud_api:app --host 0.0.0.0 --port 8000 --reload
echo.
echo Terminal 4 (Streamlit Dashboard):
echo   streamlit run src/dashboard/dashboard.py
echo.
echo Terminal 5 (Alert Consumer - Optional):
echo   python src/kafka_consumer/fraud_alert_consumer.py
echo.
echo *** Troubleshooting ***
echo.
echo To stop all services:
echo   cd docker && docker-compose down
echo.
echo To view service logs:
echo   docker-compose logs -f [service-name]
echo.
echo To check running containers:
echo   docker-compose ps
echo.
echo ==================================================
echo.
pause
