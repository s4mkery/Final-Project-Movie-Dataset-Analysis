"""Loading the TMDB movies CSV, audit key fields, and preparing analysis columns."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT_PATH = PROJECT_ROOT / "data" / "raw" / "tmdb_5000_movies.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"


def parse_genres(value: object) -> list[str]:
    """Return genre names from the dataset's JSON-like genres field."""
    if pd.isna(value) or not str(value).strip():
        return []
    try:
        parsed = json.loads(str(value))
    except (json.JSONDecodeError, TypeError):
        return []
    if not isinstance(parsed, list):
        return []
    return [
        str(item["name"])
        for item in parsed
        if isinstance(item, dict) and item.get("name")
    ]


def prepare_movies(
    input_path: Path = DEFAULT_INPUT_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return all rows, finance-complete rows, and a cleaning audit table."""
    movies = pd.read_csv(input_path)
    required = {
        "budget", "revenue", "genres", "release_date",
        "vote_average", "vote_count", "popularity",
    }
    missing_columns = required.difference(movies.columns)
    if missing_columns:
        raise ValueError(f"CSV is missing required columns: {sorted(missing_columns)}")

    movies["budget"] = pd.to_numeric(movies["budget"], errors="coerce")
    movies["revenue"] = pd.to_numeric(movies["revenue"], errors="coerce")
    movies["release_date"] = pd.to_datetime(movies["release_date"], errors="coerce")
    movies["release_year"] = movies["release_date"].dt.year
    movies["genre_names"] = movies["genres"].apply(parse_genres)
    movies["revenue_budget_multiple"] = movies["revenue"] / movies["budget"].where(
        movies["budget"] > 0
    )

    valid_finance = movies["budget"].gt(0) & movies["revenue"].gt(0)
    finance = movies.loc[valid_finance].copy()
    finance["benchmark_hit"] = (
        finance["revenue_budget_multiple"] >= 2.5
    ).astype(int)

    audit = pd.DataFrame([
        {"measure": "Rows loaded", "count": len(movies)},
        {
            "measure": "Rows with zero or missing budget",
            "count": int((movies["budget"].isna() | movies["budget"].eq(0)).sum()),
        },
        {
            "measure": "Rows with zero or missing revenue",
            "count": int((movies["revenue"].isna() | movies["revenue"].eq(0)).sum()),
        },
        {"measure": "Rows retained for budget/revenue analysis", "count": len(finance)},
        {
            "measure": "Rows with unparseable release date",
            "count": int(movies["release_year"].isna().sum()),
        },
        {
            "measure": "Rows with no parsed genres",
            "count": int(movies["genre_names"].str.len().eq(0).sum()),
        },
    ])
    return movies, finance, audit


def main() -> None:
    """Clean the default CSV and write prepared files plus an audit."""
    if not DEFAULT_INPUT_PATH.exists():
        raise FileNotFoundError(
            "TMDB CSV not found. Put tmdb_5000_movies.csv in "
            f"{DEFAULT_INPUT_PATH.parent}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    movies, finance, audit = prepare_movies(DEFAULT_INPUT_PATH)
    movies.to_csv(OUTPUT_DIR / "movies_prepared.csv", index=False)
    finance.to_csv(OUTPUT_DIR / "movies_financial.csv", index=False)
    audit.to_csv(OUTPUT_DIR / "cleaning_audit.csv", index=False)

    print("Cleaning complete.")
    print(audit.to_string(index=False))
    print(f"\nSaved cleaned files to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
