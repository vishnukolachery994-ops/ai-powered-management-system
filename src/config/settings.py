"""
Configuration settings for the application.
"""

import os
from pathlib import Path
import yaml
from dotenv import load_dotenv

# Load environment variables from the .env file in the project root
load_dotenv()

class Config:
    """Load and manage configuration from YAML file and Environment variables."""

    def __init__(self, config_file: str = None):
        """
        Initialize configuration.
        """
        base_path = Path(__file__).parent
        
        # 1. Load Prompts from YAML
        config_path = (
            base_path / "prompts.yaml"
            if config_file is None
            else Path(config_file)
        )
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)

        # 2. Database Configuration
        # We force the default to have NO password (root:@)
        self.DATABASE_URL = os.getenv(
            "DATABASE_URL", 
            "mysql+aiomysql://root:@127.0.0.1:3306/adaptive_rag_db"
        )

    def prompt(self, key: str) -> str:
        """Retrieve a prompt from configuration."""
        return self.config["prompts"][key]

# Create a single instance to be used across the app
settings = Config()