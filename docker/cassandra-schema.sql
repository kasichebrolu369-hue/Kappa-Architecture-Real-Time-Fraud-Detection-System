-- Cassandra schema for Fraud Detection System

CREATE KEYSPACE IF NOT EXISTS fraud_detection
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

USE fraud_detection;

-- Fraud Alerts Table
CREATE TABLE IF NOT EXISTS fraud_alerts (
    alert_id TEXT,
    transaction_id TEXT,
    customer_id TEXT,
    amount DECIMAL,
    merchant TEXT,
    risk_score DECIMAL,
    alert_type TEXT,
    timestamp TIMESTAMP,
    location TEXT,
    device TEXT,
    ip_address TEXT,
    PRIMARY KEY ((customer_id), timestamp)
) WITH CLUSTERING ORDER BY (timestamp DESC);

-- Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    customer_id TEXT,
    amount DECIMAL,
    merchant TEXT,
    timestamp TIMESTAMP,
    location TEXT,
    device TEXT,
    ip_address TEXT,
    transaction_type TEXT,
    status TEXT
);

-- Customer Risk Profiles
CREATE TABLE IF NOT EXISTS customer_risk_profiles (
    customer_id TEXT PRIMARY KEY,
    total_alerts INT,
    high_risk_alerts INT,
    medium_risk_alerts INT,
    total_flagged_amount DECIMAL,
    average_risk_score DECIMAL,
    last_alert_timestamp TIMESTAMP,
    updated_at TIMESTAMP
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_transactions_customer ON transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp);
CREATE INDEX IF NOT EXISTS idx_alerts_risk_score ON fraud_alerts(risk_score);
