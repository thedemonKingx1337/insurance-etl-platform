"""Load step: persist the transformed data to Parquet and a SQL database."""

import logging
from pathlib import Path

from pandas import DataFrame
from sqlalchemy import create_engine

logger = logging.getLogger(__name__)


def load_to_parquet(df: DataFrame, file_path: str) -> None:
    """Write the dataframe to a Parquet file, creating parent dirs as needed."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    logger.info("Wrote %d rows to %s", len(df), path)


def load_to_sql(
    df: DataFrame,
    table_name: str,
    connection_string: str,
    if_exists: str = "replace",
) -> None:
    """Write the dataframe to a SQL table via SQLAlchemy.

    ``connection_string`` accepts any SQLAlchemy URL, e.g.
    ``postgresql+psycopg2://user:pass@localhost:5432/insurance`` or
    ``sqlite:///data/processed/insurance.db``.
    """
    engine = create_engine(connection_string)
    try:
        df.to_sql(table_name, engine, if_exists=if_exists, index=False)
        logger.info("Wrote %d rows to SQL table '%s'", len(df), table_name)
    finally:
        engine.dispose()
