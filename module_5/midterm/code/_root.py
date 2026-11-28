"""Shared helper: put the repository root on sys.path so module_5.midterm imports work."""
from pathlib import Path
import sys

# code/ -> midterm/ -> module_5/ -> repository root
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
