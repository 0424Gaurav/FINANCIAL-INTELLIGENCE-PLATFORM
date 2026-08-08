import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.etl.pipeline import build_database

if __name__ == "__main__":
    build_database()
