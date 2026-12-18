
"""
CogniStream Configuration Module

Centralizes project settings and data directory paths.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the project root
load_dotenv(BASE_DIR / ".env")

# Project settings
PROJECT_NAME = "CogniStream"
APP_ENV = os.getenv("APP_ENV", "development")

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


def create_data_directories():
    """Create required data directories if they don't exist."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    create_data_directories()

    print(f"Project: {PROJECT_NAME}")
    print(f"Environment: {APP_ENV}")
    print(f"Project root: {BASE_DIR}")
    print(f"Raw data directory: {RAW_DATA_DIR}")
    print(f"Processed data directory: {PROCESSED_DATA_DIR}")
    print("Configuration initialized successfully!")
