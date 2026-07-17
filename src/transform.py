"""Transformation step: clean and enrich the raw insurance data."""

import logging

import pandas as pd
from pandas import DataFrame

logger = logging.getLogger(__name__)

NUMERIC_COLUMNS = ["premium", "claim_amount"]


def transform(df: DataFrame) -> DataFrame:
    """Clean the raw insurance dataframe and add derived columns.

    Cleaning rules:
      * strip surrounding whitespace from text columns
      * drop exact duplicate rows
      * coerce ``premium`` / ``claim_amount`` to numeric (invalid -> NaN)
      * fill a missing ``name`` with ``"Unknown"``
      * fill a missing ``claim_amount`` with ``0`` (no claim filed)
      * drop rows with a missing/invalid ``premium`` (a policy must have one)

    Enrichment:
      * ``claim_ratio`` = ``claim_amount / premium`` (rounded to 4 dp)
    """
    df = df.copy()
    start_rows = len(df)

    # Normalise text columns (pandas 3 reads text as the "str" dtype).
    for column in df.select_dtypes(include=["str", "object"]).columns:
        df[column] = df[column].str.strip()

    # Remove exact duplicate records.
    df = df.drop_duplicates()
    logger.info("Dropped %d duplicate rows", start_rows - len(df))

    # Coerce numeric columns; unparseable values (e.g. "ABC") become NaN.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Handle missing values.
    df["name"] = df["name"].fillna("Unknown")
    df["claim_amount"] = df["claim_amount"].fillna(0)

    # A record without a valid premium is not a usable policy.
    before = len(df)
    df = df.dropna(subset=["premium"])
    logger.info("Dropped %d rows with missing/invalid premium", before - len(df))

    # Derived metric: how much has been claimed relative to the premium paid.
    df["claim_ratio"] = (df["claim_amount"] / df["premium"]).round(4)

    return df.reset_index(drop=True)
