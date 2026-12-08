"""Module for inflation adjustment (CPI) and temporal filtering on TMDB movies."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent if SCRIPT_DIR.name == "src" else SCRIPT_DIR

DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DEFAULT_INPUT_PATH = DATA_PROCESSED_DIR / "movies_financial.csv"
DEFAULT_OUTPUT_PATH = DATA_PROCESSED_DIR / "movies_financial_adjusted.csv"

# Annual average CPI (US BLS)
CPI_ANNUAL: dict[int, float] = {
    1980: 82.4, 1981: 90.9, 1982: 96.5, 1983: 99.6, 1984: 103.9,
    1985: 107.6, 1986: 109.6, 1987: 113.6, 1988: 118.3, 1989: 124.0,
    1990: 130.7, 1991: 136.2, 1992: 140.3, 1993: 144.5, 1994: 148.2,
    1995: 152.4, 1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6,
    2000: 172.2, 2001: 177.1, 2002: 179.9, 2003: 184.0, 2004: 188.9,
    2005: 195.3, 2006: 201.6, 2007: 207.3, 2008: 215.3, 2009: 214.5,
    2010: 218.1, 2011: 224.9, 2012: 229.6, 2013: 233.0, 2014: 236.7,
    2015: 237.0, 2016: 240.0,
}


def adjust_for_inflation(
    df: pd.DataFrame,
    start_year: int = 1980,
    end_year: int = 2016,
    base_year: int = 2016,
) -> pd.DataFrame:
    
    """Filter by year range and calculate inflation-adjusted budget and revenue.

    Parameters:
        df: Input DataFrame containing 'release_year', 'budget', and 'revenue'.
        start_year: Lower year boundary (inclusive).
        end_year: Upper year boundary (inclusive).
        base_year: Target dollar reference year. Defaults to 2016

    Returns:
        Filtered DataFrame with inflation factors and adjusted figures in millions.
    """
    # Filter by release window
    filtered_df = df[df["release_year"].between(start_year, end_year)].copy()

    if base_year not in CPI_ANNUAL:
        raise ValueError("No matching years found between dataset and CPI table.")
    base_cpi = CPI_ANNUAL[base_year]

    # Inflaction factor calculation
    filtered_df["cpi"] = filtered_df["release_year"].map(CPI_ANNUAL)
    filtered_df["inflation_factor"] = (
        filtered_df["cpi"].apply(lambda cpi: base_cpi / cpi if pd.notna(cpi) and cpi > 0 else 1.0)
    )
    
    filtered_df["budget_adj_m"] = (
        (filtered_df["budget"] * filtered_df["inflation_factor"]) / 1e6
    ).round(2)

    filtered_df["revenue_adj_m"] = (
        (filtered_df["revenue"] * filtered_df["inflation_factor"]) / 1e6
    ).round(2)

    return filtered_df


def main() -> None:
    """Read cleaned financial movies, apply CPI adjustment, and save."""
    if not DEFAULT_INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Input file '{DEFAULT_INPUT_PATH}' not found.\n"
            "Run Clean File first to generate it."
        )

    DEFAULT_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df_raw_finance = pd.read_csv(DEFAULT_INPUT_PATH)
    initial_count = len(df_raw_finance)

    df_adjusted = adjust_for_inflation(df_raw_finance, start_year=1980, end_year=2016)
    final_count = len(df_adjusted)

    df_adjusted.to_csv(DEFAULT_OUTPUT_PATH, index=False)

    print("Inflation adjustment")
    print(f"- Rows before temporal filter: {initial_count}")
    print(f"- Rows retained (1980-2016):   {final_count} ({((final_count / initial_count) * 100):.1f}%)")
    print(f"- Saved output to: {DEFAULT_OUTPUT_PATH}")


if __name__ == "__main__":
    main()