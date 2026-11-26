import os
import sys
from pathlib import Path

# Dummy settings so importing the app never needs real keys or a running database.
os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("MONGODB_URL", "mongodb://localhost:27017")
os.environ.setdefault("DB_NAME", "test_db")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
