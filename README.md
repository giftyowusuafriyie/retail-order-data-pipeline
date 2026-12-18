# Retail Order ETL Pipeline

A modular Python data pipeline that extracts raw retail order records, cleans and validates fields, quarantines malformed or duplicate rows, calculates line totals, and loads clean records into a SQLite database and CSV output.

## Pipeline Flow

`data/raw/sample_orders.csv` -> `src/extract.py` -> `src/transform.py` -> `src/load.py` (`data/processed/clean_orders.csv`, `data/processed/rejected_orders.csv`, `data/pipeline.db`)

## Project Structure

```text
retail-order-data-pipeline/
├── data/
│   ├── raw/
│   │   └── sample_orders.csv
│   └── processed/
├── src/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py
├── tests/
│   └── test_pipeline.py
├── .gitignore
└── README.md