from pathlib import Path
from src.extract import extract_orders
from src.transform import transform_orders
from src.load import load_outputs


def run_pipeline(
    raw_csv: str | Path = "data/raw/sample_orders.csv",
    processed_dir: str | Path = "data/processed",
    db_path: str | Path = "data/pipeline.db",
) -> dict[str, object]:
    """Execute the full Extract -> Transform -> Load workflow and return a run summary."""
    raw_df = extract_orders(raw_csv)
    result = transform_orders(raw_df)
    paths = load_outputs(
        valid_df=result.valid_df,
        rejected_df=result.rejected_df,
        processed_dir=processed_dir,
        db_path=db_path,
    )

    completed_revenue = float(
        result.valid_df.loc[result.valid_df["status"] == "Completed", "line_total"].sum()
    )

    summary = {
        "rows_read": len(raw_df),
        "rows_valid": len(result.valid_df),
        "rows_rejected": len(result.rejected_df),
        "completed_revenue": round(completed_revenue, 2),
        "artifacts": {k: str(v) for k, v in paths.items()},
    }
    return summary


def main() -> None:
    summary = run_pipeline()
    print("=== Retail Order Pipeline Summary ===")
    print(f"Rows read:          {summary['rows_read']}")
    print(f"Valid rows loaded:  {summary['rows_valid']}")
    print(f"Rejected rows:      {summary['rows_rejected']}")
    print(f"Completed revenue:  ${summary['completed_revenue']:.2f}")
    print("Outputs:")
    for name, path in summary["artifacts"].items():
        print(f"  - {name}: {path}")


if __name__ == "__main__":
    main()