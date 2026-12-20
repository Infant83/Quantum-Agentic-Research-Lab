"""Checkout entry point for the same checker that ships in paper-workflow."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/paper-workflow/scripts"))
from check_paper import run

if __name__ == "__main__":
    run()
