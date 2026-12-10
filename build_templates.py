"""Rebuild derived HistoTrace v4 data, statistics and diagrams from canonical templates."""
from pathlib import Path
import subprocess
if __name__ == "__main__":
    subprocess.run(["node", str(Path(__file__).resolve().with_name("build_dataset.mjs"))], check=True)
