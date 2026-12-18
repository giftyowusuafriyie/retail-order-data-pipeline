from contextlib import closing
import gc
from pathlib import Path
import sqlite3
import tempfile
import unittest
import pandas as pd

from src.transform import transform_orders
from src.pipeline import run_pipeline


class TestRetailOrderPipeline(unittest.TestCase):
    def test_transform_separates_valid_and_invalid_rows(self) -> None:
        raw_df = pd.DataFrame(
            [
                {
                    "order_id": "ORD-1",
                    "order_date": "2026-10-01",
                    "customer_name": " Ama ",
                    "category": "Books",
                    "quantity": "2",
                    "unit_price": "15.5",
                    "status": "completed",
                },
                {
                    "order_id": "ORD-1",
                    "order_date": "2026-10-01",
                    "customer_name": "Ama",
                    "category": "Books",
                    "quantity": "2",
                    "unit_price": "15.5",
                    "status": "Completed",
                },
                {
                    "order_id": "ORD-2",
                    "order_date": "2026-10-02",
                    "customer_name": "Kofi",
                    "category": "Books",
                    "quantity": "-3",
                    "unit_price": "10.0",
                    "status": "Completed",
                },
            ]
        )

        outcome = transform_orders(raw_df)
        self.assertEqual(len(outcome.valid_df), 1)
        self.assertEqual(len(outcome.rejected_df), 2)
        self.assertEqual(outcome.valid_df.loc[0, "line_total"], 31.0)
        self.assertEqual(outcome.valid_df.loc[0, "status"], "Completed")
        self.assertIn("duplicate_order_id", outcome.rejected_df.loc[0, "reject_reason"])
        self.assertIn("invalid_quantity", outcome.rejected_df.loc[1, "reject_reason"])

    def test_end_to_end_pipeline_creates_outputs_and_db(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            tmp_path = Path(tmp)
            raw_file = tmp_path / "orders.csv"
            raw_file.write_text(
                "order_id,order_date,customer_name,category,quantity,unit_price,status\n"
                "ORD-10,2026-10-05,Yaw,Tech,2,50.00,Completed\n"
                "ORD-11,bad-date,Esi,Tech,1,20.00,Completed\n",
                encoding="utf-8",
            )

            summary = run_pipeline(
                raw_csv=raw_file,
                processed_dir=tmp_path / "processed",
                db_path=tmp_path / "test.db",
            )

            self.assertEqual(summary["rows_read"], 2)
            self.assertEqual(summary["rows_valid"], 1)
            self.assertEqual(summary["rows_rejected"], 1)
            self.assertEqual(summary["completed_revenue"], 100.0)

            with closing(sqlite3.connect(tmp_path / "test.db")) as conn:
                with conn:
                    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            gc.collect()
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()