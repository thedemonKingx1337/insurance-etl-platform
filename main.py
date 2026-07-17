"""Entry point for the insurance ETL pipeline.

Runs extract -> validate -> transform -> load and writes the cleaned data to a
Parquet file and (optionally) a SQL database.

Configuration via environment variables:
  RAW_DATA_PATH   raw CSV location   (default: data/raw/insurance.csv)
  PROCESSED_PATH  parquet output     (default: data/processed/insurance.parquet)
  DB_URL          SQLAlchemy URL     (default: sqlite:///data/processed/insurance.db)
  DB_TABLE        target table name  (default: insurance_policies)
"""

import logging
import os

from src.extract import extract_csv
from src.load import load_to_parquet, load_to_sql
from src.transform import transform
from src.validate import validate_columns

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("insurance_etl")


def run_pipeline() -> None:
    raw_path = os.getenv("RAW_DATA_PATH", "data/raw/insurance.csv")
    processed_path = os.getenv("PROCESSED_PATH", "data/processed/insurance.parquet")
    db_url = os.getenv("DB_URL", "sqlite:///data/processed/insurance.db")
    db_table = os.getenv("DB_TABLE", "insurance_policies")

    logger.info("Extracting from %s", raw_path)
    df = extract_csv(raw_path)
    logger.info("Extracted %d rows", len(df))

    logger.info("Validating columns")
    validate_columns(df)

    logger.info("Transforming data")
    df = transform(df)
    logger.info("Transformed to %d clean rows", len(df))

    logger.info("Loading to Parquet: %s", processed_path)
    load_to_parquet(df, processed_path)

    logger.info("Loading to SQL table '%s'", db_table)
    load_to_sql(df, db_table, db_url)

    logger.info("Pipeline completed successfully")
    print(df)


def main() -> None:
    try:
        run_pipeline()
    except FileNotFoundError as e:
        logger.error("File not found: %s", e)
    except ValueError as e:
        logger.error("Validation error: %s", e)


if __name__ == "__main__":
    main()
