"""
Configuration module for Kappa Fraud Detection System
Loads and manages configuration from YAML and environment variables
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any

class Config:
    """Configuration handler for the fraud detection system"""
    
    def __init__(self, config_file: str = "config/config.yaml"):
        self.config_file = Path(config_file)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return yaml.safe_load(f)
        return {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot notation (e.g., 'kafka.bootstrap_servers')"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value if value is not None else default
    
    def override_with_env(self) -> None:
        """Override configuration with environment variables"""
        env_mappings = {
            'KAFKA_BOOTSTRAP': 'kafka.bootstrap_servers',
            'SPARK_MASTER': 'spark.master',
            'CASSANDRA_HOSTS': 'storage.cassandra.contact_points',
            'ES_HOST': 'storage.elasticsearch.host',
            'API_PORT': 'api.port',
            'LOG_LEVEL': 'logging.level',
        }
        
        for env_var, config_key in env_mappings.items():
            if env_var in os.environ:
                # You would need to implement nested dict setting here
                pass
    
    def __repr__(self) -> str:
        return f"Config({self.config_file})"

# Global config instance
config = Config()
