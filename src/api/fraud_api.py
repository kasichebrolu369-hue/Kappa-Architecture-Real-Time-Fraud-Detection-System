"""
FastAPI Backend for Fraud Detection System
Provides REST API endpoints for fraud alerts and analytics
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging
import asyncio
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Data models
class Transaction(BaseModel):
    transaction_id: str
    customer_id: str
    amount: float
    merchant: str
    timestamp: str
    location: str
    device: str


class FraudAlert(BaseModel):
    transaction_id: str
    customer_id: str
    amount: float
    merchant: str
    risk_score: float
    alert_type: str
    timestamp: str
    location: str
    device: str
    ip_address: str


class AlertStatistics(BaseModel):
    total_alerts: int
    high_risk_alerts: int
    medium_risk_alerts: int
    total_amount_flagged: float
    top_merchants: Dict[str, int]
    top_customers: List[Dict[str, any]]
    time_range: str


# Initialize FastAPI app
app = FastAPI(
    title="Fraud Detection API",
    description="Real-time fraud detection system for banking transactions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with database in production)
alerts_storage: List[FraudAlert] = []
transaction_storage: List[Transaction] = []


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Kappa Fraud Detection API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "alerts_count": len(alerts_storage),
        "transactions_count": len(transaction_storage)
    }


@app.post("/alerts")
async def create_fraud_alert(alert: FraudAlert):
    """Create a new fraud alert"""
    try:
        alerts_storage.append(alert)
        logger.warning(f"Fraud alert created: {alert.transaction_id} - Risk: {alert.risk_score}")
        
        return {
            "status": "success",
            "alert_id": alert.transaction_id,
            "message": "Alert recorded"
        }
    except Exception as e:
        logger.error(f"Error creating alert: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/alerts")
async def get_alerts(
    limit: int = Query(100, ge=1, le=1000),
    risk_threshold: float = Query(0.0, ge=0.0, le=1.0),
    customer_id: Optional[str] = None
):
    """Get fraud alerts with optional filtering"""
    filtered_alerts = alerts_storage
    
    # Filter by customer
    if customer_id:
        filtered_alerts = [a for a in filtered_alerts if a.customer_id == customer_id]
    
    # Filter by risk score
    if risk_threshold > 0:
        filtered_alerts = [a for a in filtered_alerts if a.risk_score >= risk_threshold]
    
    # Sort by timestamp (newest first) and limit
    sorted_alerts = sorted(filtered_alerts, key=lambda x: x.timestamp, reverse=True)
    return sorted_alerts[:limit]


@app.get("/alerts/{alert_id}")
async def get_alert(alert_id: str):
    """Get specific alert by ID"""
    for alert in alerts_storage:
        if alert.transaction_id == alert_id:
            return alert
    
    raise HTTPException(status_code=404, detail="Alert not found")


@app.post("/transactions")
async def log_transaction(transaction: Transaction):
    """Log a transaction"""
    try:
        transaction_storage.append(transaction)
        logger.info(f"Transaction logged: {transaction.transaction_id}")
        
        return {
            "status": "success",
            "transaction_id": transaction.transaction_id,
            "message": "Transaction recorded"
        }
    except Exception as e:
        logger.error(f"Error logging transaction: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/transactions/{transaction_id}")
async def get_transaction(transaction_id: str):
    """Get transaction details"""
    for txn in transaction_storage:
        if txn.transaction_id == transaction_id:
            return txn
    
    raise HTTPException(status_code=404, detail="Transaction not found")


@app.get("/statistics")
async def get_statistics(hours: int = Query(24, ge=1, le=720)):
    """Get fraud statistics"""
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    # Filter recent alerts
    recent_alerts = [
        a for a in alerts_storage
        if datetime.fromisoformat(a.timestamp) > cutoff_time
    ]
    
    # Calculate statistics
    high_risk = [a for a in recent_alerts if a.risk_score >= 0.7]
    medium_risk = [a for a in recent_alerts if 0.4 <= a.risk_score < 0.7]
    
    # Top merchants
    merchant_counts = defaultdict(int)
    for alert in recent_alerts:
        merchant_counts[alert.merchant] += 1
    
    top_merchants = dict(sorted(merchant_counts.items(), key=lambda x: x[1], reverse=True)[:5])
    
    # Top customers
    customer_counts = defaultdict(float)
    for alert in recent_alerts:
        customer_counts[alert.customer_id] += alert.amount
    
    top_customers = [
        {"customer_id": cid, "total_flagged": amount}
        for cid, amount in sorted(customer_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    ]
    
    return AlertStatistics(
        total_alerts=len(recent_alerts),
        high_risk_alerts=len(high_risk),
        medium_risk_alerts=len(medium_risk),
        total_amount_flagged=sum(a.amount for a in recent_alerts),
        top_merchants=top_merchants,
        top_customers=top_customers,
        time_range=f"Last {hours} hours"
    )


@app.get("/customers/{customer_id}/risk")
async def get_customer_risk(customer_id: str, days: int = Query(7, ge=1, le=90)):
    """Get customer risk profile"""
    cutoff_time = datetime.utcnow() - timedelta(days=days)
    
    customer_alerts = [
        a for a in alerts_storage
        if a.customer_id == customer_id and datetime.fromisoformat(a.timestamp) > cutoff_time
    ]
    
    if not customer_alerts:
        return {
            "customer_id": customer_id,
            "risk_level": "low",
            "alerts_count": 0,
            "total_flagged_amount": 0.0
        }
    
    avg_risk = sum(a.risk_score for a in customer_alerts) / len(customer_alerts)
    
    if avg_risk >= 0.7:
        risk_level = "high"
    elif avg_risk >= 0.4:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    return {
        "customer_id": customer_id,
        "risk_level": risk_level,
        "average_risk_score": avg_risk,
        "alerts_count": len(customer_alerts),
        "total_flagged_amount": sum(a.amount for a in customer_alerts),
        "last_alert": customer_alerts[-1].timestamp if customer_alerts else None
    }


@app.get("/dashboard/summary")
async def get_dashboard_summary():
    """Get dashboard summary"""
    if not alerts_storage:
        return {
            "total_alerts": 0,
            "alerts_last_hour": 0,
            "high_risk_alerts": 0,
            "total_amount_flagged": 0.0,
            "average_risk_score": 0.0
        }
    
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    last_hour_alerts = [
        a for a in alerts_storage
        if datetime.fromisoformat(a.timestamp) > one_hour_ago
    ]
    
    high_risk_alerts = [a for a in alerts_storage if a.risk_score >= 0.7]
    
    return {
        "total_alerts": len(alerts_storage),
        "alerts_last_hour": len(last_hour_alerts),
        "high_risk_alerts": len(high_risk_alerts),
        "total_amount_flagged": sum(a.amount for a in alerts_storage),
        "average_risk_score": sum(a.risk_score for a in alerts_storage) / len(alerts_storage),
        "unique_customers_flagged": len(set(a.customer_id for a in alerts_storage))
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
