# Insurance ETL Platform

A small, self-contained ETL pipeline that ingests raw insurance policy data,
validates and cleans it, and loads the result into Parquet and a SQL database.

## Pipeline

```
extract  ->  validate  ->  transform  ->  load
 (CSV)      (columns)      (clean +        (Parquet + SQL)
                            enrich)
```

| Step | Module | What it does |
|------|--------|--------------|
| Extract | [src/extract.py](src/extract.py) | Reads the raw CSV into a DataFrame. |
| Validate | [src/validate.py](src/validate.py) | Ensures all required columns are present. |
| Transform | [src/transform.py](src/transform.py) | Drops duplicates, coerces `premium`/`claim_amount` to numeric, fills missing `name`/`claim_amount`, drops rows with an invalid premium, and derives `claim_ratio`. |
| Load | [src/load.py](src/load.py) | Writes the cleaned data to Parquet and a SQL table. |

## Requirements

- Python 3.12+
- [Poetry](https://python-poetry.org/)

## Setup

```bash
poetry install
```

## Run

```bash
poetry run python main.py
```

By default this reads `data/raw/insurance.csv`, writes
`data/processed/insurance.parquet`, and loads a SQLite database at
`data/processed/insurance.db` (table `insurance_policies`).

## Configuration

Override defaults with environment variables (see [.env.example](.env.example)):

| Variable | Default | Description |
|----------|---------|-------------|
| `RAW_DATA_PATH` | `data/raw/insurance.csv` | Raw input CSV. |
| `PROCESSED_PATH` | `data/processed/insurance.parquet` | Parquet output. |
| `DB_URL` | `sqlite:///data/processed/insurance.db` | Any SQLAlchemy URL (e.g. PostgreSQL). |
| `DB_TABLE` | `insurance_policies` | Target table name. |

To load into PostgreSQL instead of SQLite:

```bash
DB_URL="postgresql+psycopg2://user:password@localhost:5432/insurance" poetry run python main.py
```

## Tests

```bash
poetry run pytest
```

## Project structure

```
insurance-etl-platform/
├── data/
│   └── raw/insurance.csv       # sample raw data
├── src/
│   ├── extract.py
│   ├── validate.py
│   ├── transform.py
│   └── load.py
├── tests/
│   └── test_pipeline.py
├── main.py                     # pipeline entry point
└── pyproject.toml
```
