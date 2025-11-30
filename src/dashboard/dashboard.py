"""
Streamlit Dashboard for Real-Time Fraud Detection Monitoring
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import json

# Page config
st.set_page_config(
    page_title="Fraud Detection Dashboard",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .high-risk { color: #d32f2f; }
    .medium-risk { color: #f57c00; }
    .low-risk { color: #388e3c; }
    .alert-box {
        background-color: #ffebee;
        border-left: 4px solid #d32f2f;
        padding: 10px;
        margin: 5px 0;
        border-radius: 3px;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def fetch_data(endpoint: str, params: dict = None):
    """Fetch data from API"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"Failed to fetch from {endpoint}: {e}")
    return None

# Header
st.title("🚨 Real-Time Fraud Detection Dashboard")
st.markdown("---")

# Sidebar - Filters
st.sidebar.title("Filters & Settings")
refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 5, 60, 10)
risk_threshold = st.sidebar.slider("Risk Score Threshold", 0.0, 1.0, 0.5)
hours_range = st.sidebar.selectbox("Time Range", [1, 6, 24, 72, 168])

# Main metrics row
col1, col2, col3, col4, col5 = st.columns(5)

# Fetch dashboard summary
summary = fetch_data("/dashboard/summary")
stats = fetch_data("/statistics", {"hours": hours_range})

if summary:
    with col1:
        st.metric(
            label="Total Alerts",
            value=summary.get('total_alerts', 0),
            delta=summary.get('alerts_last_hour', 0)
        )
    
    with col2:
        st.metric(
            label="High Risk",
            value=summary.get('high_risk_alerts', 0),
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="Amount Flagged",
            value=f"${summary.get('total_amount_flagged', 0):,.2f}"
        )
    
    with col4:
        st.metric(
            label="Avg Risk Score",
            value=f"{summary.get('average_risk_score', 0):.2f}"
        )
    
    with col5:
        st.metric(
            label="Unique Customers",
            value=summary.get('unique_customers_flagged', 0)
        )

st.markdown("---")

# Charts row
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Alert Distribution by Risk Level")
    if stats:
        risk_data = {
            'Risk Level': ['High (≥0.7)', 'Medium (0.4-0.7)', 'Low (<0.4)'],
            'Count': [
                stats.get('high_risk_alerts', 0),
                stats.get('medium_risk_alerts', 0),
                stats.get('total_alerts', 0) - stats.get('high_risk_alerts', 0) - stats.get('medium_risk_alerts', 0)
            ]
        }
        df_risk = pd.DataFrame(risk_data)
        fig = px.pie(
            df_risk,
            values='Count',
            names='Risk Level',
            color_discrete_map={
                'High (≥0.7)': '#d32f2f',
                'Medium (0.4-0.7)': '#f57c00',
                'Low (<0.4)': '#388e3c'
            }
        )
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("💰 Top Merchants with Alerts")
    if stats and stats.get('top_merchants'):
        merchant_data = {
            'Merchant': list(stats['top_merchants'].keys()),
            'Alert Count': list(stats['top_merchants'].values())
        }
        df_merchants = pd.DataFrame(merchant_data)
        fig = px.bar(
            df_merchants,
            x='Merchant',
            y='Alert Count',
            color='Alert Count',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Recent alerts
st.subheader("🚨 Recent Fraud Alerts")
alerts = fetch_data("/alerts", {"limit": 50, "risk_threshold": risk_threshold})

if alerts:
    df_alerts = pd.DataFrame(alerts)
    
    # Create risk level column
    df_alerts['Risk Level'] = df_alerts['risk_score'].apply(
        lambda x: "🔴 High" if x >= 0.7 else ("🟠 Medium" if x >= 0.4 else "🟢 Low")
    )
    
    # Display as expandable alerts
    for idx, alert in df_alerts.iterrows():
        with st.expander(f"Alert {idx+1}: {alert['transaction_id']} - {alert['Risk Level']}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write(f"**Customer:** {alert['customer_id']}")
                st.write(f"**Amount:** ${alert['amount']:,.2f}")
                st.write(f"**Merchant:** {alert['merchant']}")
            
            with col2:
                st.write(f"**Risk Score:** {alert['risk_score']:.2f}")
                st.write(f"**Location:** {alert['location']}")
                st.write(f"**Device:** {alert['device']}")
            
            with col3:
                st.write(f"**Timestamp:** {alert['timestamp']}")
                st.write(f"**Alert Type:** {alert['alert_type']}")
                st.write(f"**IP Address:** {alert['ip_address']}")
else:
    st.info("No alerts found with the selected filters")

st.markdown("---")

# Top customers
col1, col2 = st.columns(2)

with col1:
    st.subheader("👥 Riskiest Customers")
    if stats and stats.get('top_customers'):
        df_customers = pd.DataFrame(stats['top_customers'])
        st.dataframe(df_customers, use_container_width=True)

with col2:
    st.subheader("📈 Fraud Statistics")
    if stats:
        st.metric("Total Alerts (Period)", stats.get('total_alerts', 0))
        st.metric("Total Amount Flagged", f"${stats.get('total_amount_flagged', 0):,.2f}")
        st.metric("Average Risk Score", f"{sum(alert['risk_score'] for alert in alerts) / len(alerts):.2f}" if alerts else "N/A")

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
with col2:
    st.caption(f"Auto-refresh: every {refresh_interval}s")
with col3:
    if st.button("🔄 Refresh Now"):
        st.rerun()
