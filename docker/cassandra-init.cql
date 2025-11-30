#!/bin/bash
# Initialization script for Cassandra

# Wait for Cassandra to start
sleep 30

# Create keyspace and tables
cqlsh cassandra -f /docker-entrypoint-initdb.d/cassandra-init.cql
