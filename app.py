"""
Entry point for the Fintech M&A Pricing Intelligence Platform dashboard.

Run:
    streamlit run app.py

All actual page logic lives in src/dashboard.py — this file just wires
the package path and launches it, so `streamlit run` has a single
predictable root-level target.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from dashboard import main  # noqa: E402

if __name__ == "__main__":
    main()
