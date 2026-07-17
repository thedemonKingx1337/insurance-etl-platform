"""Validation step: ensure the raw data has the columns the pipeline needs."""

import logging

from pandas import DataFrame

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["customer_id", "name", "policy_type", "premium", "claim_amount"]


def validate_columns(df: DataFrame) -> None:
    """Raise ``ValueError`` if any required column is missing."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")
    logger.info("All %d required columns present", len(REQUIRED_COLUMNS))
