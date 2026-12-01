import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "test_data"


def read_csv(filename: str) -> list[dict]:
    with open(DATA_DIR / filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
