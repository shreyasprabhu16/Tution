"""
Vercel Python Serverless entrypoint for JNANASIRI FastAPI backend.
Reuses the single existing FastAPI app from backend/app/main.py with zero duplication.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("VERCEL", "1")

from app.main import app  # noqa: E402, F401
