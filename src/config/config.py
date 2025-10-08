from typing import Dict
import os
import yaml
from dotenv import load_dotenv

class MCPConfig:
    """Configuration class for MCP Server."""
    
    def __init__(self, config_path: str = None):
        load_dotenv()  # Load environment variables
        
        self.config = {
            'aws': {
                'region': os.getenv('AWS_REGION', 'ap-south-1')
            },
            'server': {
                'name': 'MCP Server',
                'version': '1.0.0',
                'description': 'MCP server'
            },
            'logging': {
                'level': os.getenv('LOG_LEVEL', 'INFO'),
                'file': './logs/mcp.log'
            }
        }
        
        # Override with config file if provided
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                file_config = yaml.safe_load(f)
                self._deep_update(self.config, file_config)
    
    def get(self, key: str, default=None):
        """Get configuration value using dot notation (e.g., 'aws.region')"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    def get_aws_region(self) -> str:
        """Get AWS region configuration."""
        return self.get('aws.region', 'ap-south-1')
    
    def get_dynamodb_tables(self) -> Dict[str, str]:
        """Get DynamoDB table names."""
        return self.get('aws.dynamodb.tables', {})
    
    
    def update(self, updates: Dict):
        """Update configuration"""
        self._deep_update(self.config, updates)
    
    def _deep_update(self, d: Dict, u: Dict):
        """Recursively update dictionary d with values from dictionary u"""
        for k, v in u.items():
            if isinstance(v, dict) and k in d and isinstance(d[k], dict):
                self._deep_update(d[k], v)
            else:
                d[k] = v

# Backward compatibility alias
Config = MCPConfig
