from pathlib import Path
import pandas as pd


def extract_orders(csv_path: str | Path) -> pd.DataFrame:
    """Read raw order records from a CSV file without mutating the source file."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw data file not found: {path}")

    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    return df