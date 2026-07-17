"""Tests for the insurance ETL pipeline steps."""

from io import StringIO

import pandas as pd
import pytest

from src.extract import extract_csv
from src.transform import transform
from src.validate import REQUIRED_COLUMNS, validate_columns

# Same shape and dirty rows as data/raw/insurance.csv. Parsed via read_csv so
# column dtypes match exactly what the real extract step produces.
RAW_CSV = """customer_id,name,policy_type,premium,claim_amount
101,Rahul Nair,Health,18500,1000
102,Akhil Joseph,Life,,2000
103,Aravind,Health,7000,
103,Aravind,Health,7000,
104,,Auto,9800,5000
105,John,Health,ABC,500
"""


@pytest.fixture
def raw_df() -> pd.DataFrame:
    return pd.read_csv(StringIO(RAW_CSV))


# --- extract -------------------------------------------------------------

def test_extract_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        extract_csv("data/raw/does_not_exist.csv")


def test_extract_reads_real_csv():
    df = extract_csv("data/raw/insurance.csv")
    assert not df.empty
    assert list(df.columns) == REQUIRED_COLUMNS


# --- validate ------------------------------------------------------------

def test_validate_passes_with_all_columns(raw_df):
    validate_columns(raw_df)  # should not raise


def test_validate_raises_on_missing_column(raw_df):
    with pytest.raises(ValueError, match="premium"):
        validate_columns(raw_df.drop(columns=["premium"]))


# --- transform -----------------------------------------------------------

def test_transform_drops_duplicates(raw_df):
    out = transform(raw_df)
    assert out["customer_id"].tolist().count(103) == 1


def test_transform_drops_invalid_premium(raw_df):
    out = transform(raw_df)
    # Row 105 ("ABC" premium) and row 102 (missing premium) are dropped.
    assert 105 not in out["customer_id"].tolist()
    assert 102 not in out["customer_id"].tolist()


def test_transform_fills_missing_values(raw_df):
    out = transform(raw_df)
    assert (out["name"] == "Unknown").any()          # row 104 had no name
    assert out["claim_amount"].isna().sum() == 0     # missing claims -> 0


def test_transform_adds_claim_ratio(raw_df):
    out = transform(raw_df)
    assert "claim_ratio" in out.columns
    expected = round(1000 / 18500, 4)
    row = out.loc[out["customer_id"] == 101].iloc[0]
    assert row["claim_ratio"] == expected
