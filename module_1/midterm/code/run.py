"""Stable submission entry point; executes the maintained SG1 implementation."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from live_demo import main

if __name__ == "__main__":
    raise SystemExit(main())
