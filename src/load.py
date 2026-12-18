from contextlib import closing
from pathlib import Path
import sqlite3
import pandas as pd


def load_outputs(
    valid_df: pd.DataFrame,
    rejected_df: pd.DataFrame,
    processed_dir: str | Path,
    db_path: str | Path,
) -> dict[str, Path]:
    """Save clean and rejected records to CSV files and load clean records into SQLite."""
    out_dir = Path(processed_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    sqlite_path = Path(db_path)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)

    clean_csv = out_dir / "clean_orders.csv"
    rejected_csv = out_dir / "rejected_orders.csv"

    valid_df.to_csv(clean_csv, index=False)
    rejected_df.to_csv(rejected_csv, index=False)

    with closing(sqlite3.connect(sqlite_path)) as conn:
        with conn:
            valid_df.to_sql("orders", conn, if_exists="replace", index=False)

    return {
        "clean_csv": clean_csv,
        "rejected_csv": rejected_csv,
        "sqlite_db": sqlite_path,
    }