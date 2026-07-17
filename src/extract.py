"""Extract step: read the raw insurance data from a CSV file."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def extract_csv(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"The file {file_path} does not exist.")
    df = pd.read_csv(path)
    logger.info("Read %d rows and %d columns from %s", len(df), df.shape[1], file_path)
    return df
