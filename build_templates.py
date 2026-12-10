"""Rebuild HistoTrace v5 graph-derived data, statistics, diagrams and Explorer."""
from pathlib import Path
import subprocess
if __name__ == "__main__":
    subprocess.run(["node", str(Path(__file__).resolve().with_name("build_dataset.mjs"))], check=True)
