"""
Spark Structured Streaming Pipeline
Real-time fraud detection using Spark + Kafka
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, from_json, schema_of_json, get_json_object,
    window, count, avg, max, min, struct, to_json
)
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, BooleanType, LongType
import logging
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FraudDetectionStreamingPipeline:
    """Spark Structured Streaming pipeline for fraud detection"""
    
    def __init__(self, kafka_bootstrap: str = "localhost:9092"):
        self.kafka_bootstrap = kafka_bootstrap
        self.spark = self._create_spark_session()
        self.transaction_schema = self._define_transaction_schema()
    
    def _create_spark_session(self) -> SparkSession:
        """Create Spark session"""
        return SparkSession.builder \
            .appName("Kappa-Fraud-Detection") \
            .master("local[*]") \
            .config("spark.sql.shuffle.partitions", 4) \
            .config("spark.streaming.kafka.maxRatePerPartition", 1000) \
            .getOrCreate()
    
    def _define_transaction_schema(self) -> StructType:
        """Define schema for incoming transactions"""
        return StructType([
            StructField("transaction_id", StringType()),
            StructField("customer_id", StringType()),
            StructField("amount", DoubleType()),
            StructField("currency", StringType()),
            StructField("merchant", StringType()),
            StructField("merchant_category", StringType()),
            StructField("device", StringType()),
            StructField("ip_address", StringType()),
            StructField("location", StringType()),
            StructField("country", StringType()),
            StructField("latitude", DoubleType()),
            StructField("longitude", DoubleType()),
            StructField("timestamp", StringType()),
            StructField("transaction_type", StringType()),
            StructField("success", BooleanType()),
            StructField("otp_verified", BooleanType()),
            StructField("is_fraud", BooleanType()),
        ])
    
    def read_from_kafka(self, topic: str = "transactions_raw"):
        """Read transactions from Kafka"""
        logger.info(f"Reading from Kafka topic: {topic}")
        
        df = self.spark \
            .readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_bootstrap) \
            .option("subscribe", topic) \
            .option("startingOffsets", "earliest") \
            .load()
        
        # Parse JSON
        df = df.select(
            from_json(col("value").cast(StringType()), self.transaction_schema).alias("data")
        ).select("data.*")
        
        return df
    
    def add_fraud_features(self, df):
        """Add features for fraud detection"""
        logger.info("Adding fraud detection features...")
        
        # Parse timestamp
        df = df.withColumn("event_timestamp", col("timestamp"))
        
        # Amount-based features
        df = df.withColumn("high_amount", (col("amount") > 5000).cast("double"))
        df = df.withColumn("very_high_amount", (col("amount") > 10000).cast("double"))
        
        # Transaction type features
        df = df.withColumn("is_withdrawal", (col("transaction_type") == "withdrawal").cast("double"))
        df = df.withColumn("is_transfer", (col("transaction_type") == "transfer").cast("double"))
        
        # OTP features
        df = df.withColumn("otp_not_verified", (~col("otp_verified")).cast("double"))
        
        return df
    
    def aggregate_customer_features(self, df, window_duration: str = "10 minutes"):
        """Aggregate customer transaction features over time windows"""
        logger.info(f"Aggregating features with window: {window_duration}")
        
        # Window-based aggregations
        windowed = df.groupBy(
            window(col("event_timestamp"), window_duration),
            col("customer_id")
        ).agg(
            count("*").alias("transaction_count"),
            avg("amount").alias("avg_amount"),
            max("amount").alias("max_amount"),
            min("amount").alias("min_amount"),
            count(col("high_amount") == 1).alias("high_amount_count"),
            count(col("is_withdrawal") == 1).alias("withdrawal_count"),
            count(col("otp_not_verified") == 1).alias("failed_otp_count"),
        )
        
        return windowed
    
    def detect_fraud(self, df):
        """Apply fraud detection rules"""
        logger.info("Applying fraud detection rules...")
        
        # Rule 1: High amount transactions
        df = df.withColumn(
            "rule_high_amount",
            (col("amount") > 5000).cast("double")
        )
        
        # Rule 2: Failed OTP attempts
        df = df.withColumn(
            "rule_failed_otp",
            ((~col("otp_verified")) & (col("transaction_type").isin(["withdrawal", "transfer"]))).cast("double")
        )
        
        # Rule 3: Velocity attack (multiple transactions)
        df = df.withColumn(
            "rule_velocity",
            (col("high_amount") * col("is_withdrawal")).cast("double")
        )
        
        # Combine rules into fraud risk score
        df = df.withColumn(
            "fraud_risk_score",
            (col("rule_high_amount") * 0.4 +
             col("rule_failed_otp") * 0.3 +
             col("rule_velocity") * 0.3)
        )
        
        # Flag as fraud alert if risk score > 0.5
        df = df.withColumn(
            "is_fraud_alert",
            (col("fraud_risk_score") > 0.5).cast("boolean")
        )
        
        return df
    
    def create_fraud_alerts(self, df):
        """Create fraud alert records"""
        alerts = df.filter(col("is_fraud_alert") == True).select(
            col("transaction_id"),
            col("customer_id"),
            col("amount"),
            col("merchant"),
            col("location"),
            col("timestamp"),
            col("fraud_risk_score").alias("risk_score"),
            struct(
                col("rule_high_amount"),
                col("rule_failed_otp"),
                col("rule_velocity")
            ).alias("triggered_rules"),
            col("device"),
            col("ip_address"),
        )
        
        return alerts
    
    def write_alerts_to_kafka(self, alerts_df, output_topic: str = "fraud_alerts"):
        """Write fraud alerts to Kafka"""
        logger.info(f"Writing alerts to Kafka topic: {output_topic}")
        
        query = alerts_df.select(
            col("customer_id").alias("key"),
            to_json(struct("*")).alias("value")
        ).writeStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_bootstrap) \
            .option("topic", output_topic) \
            .option("checkpointLocation", "/tmp/fraud_alerts_checkpoint") \
            .outputMode("append") \
            .start()
        
        return query
    
    def write_to_console(self, df, output_name: str = "stream", truncate: bool = False):
        """Write stream to console (for debugging)"""
        query = df.writeStream \
            .outputMode("append") \
            .format("console") \
            .option("truncate", truncate) \
            .start()
        
        return query
    
    def run_pipeline(self):
        """Execute the complete fraud detection pipeline"""
        logger.info("Starting Fraud Detection Pipeline...")
        
        # Read from Kafka
        raw_transactions = self.read_from_kafka(topic="transactions_raw")
        
        # Add features
        enriched_transactions = self.add_fraud_features(raw_transactions)
        
        # Detect fraud
        fraud_scored = self.detect_fraud(enriched_transactions)
        
        # Create alerts
        fraud_alerts = self.create_fraud_alerts(fraud_scored)
        
        # Write alerts to Kafka
        alerts_query = self.write_alerts_to_kafka(fraud_alerts)
        
        # Also write to console for monitoring
        console_query = self.write_to_console(
            fraud_alerts.select(
                "transaction_id",
                "customer_id",
                "amount",
                "risk_score",
                "timestamp"
            ),
            output_name="fraud_alerts"
        )
        
        # Wait for streams to terminate
        self.spark.streams.awaitAnyTermination()


def main():
    """Main entry point"""
    pipeline = FraudDetectionStreamingPipeline(kafka_bootstrap="localhost:9092")
    pipeline.run_pipeline()


if __name__ == "__main__":
    main()
