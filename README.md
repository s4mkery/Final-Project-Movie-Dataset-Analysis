# Final-Project-Movie-Dataset-Analysis

# TMDB 5000 Movie Dataset Analysis

Starter workspace for the final project by Margaret Nunayon and Luis F. Llerena.

## Research questions

1. Is a larger movie budget associated with higher revenue?
2. Do genres differ in revenue-to-budget multiples or audience ratings?
3. Is TMDB popularity associated with revenue or vote count?
4. How have budgets, revenues, and ratings changed over time?

The proposed financial benchmark is `revenue / budget >= 2.5`. This is a gross-revenue-to-budget proxy, not measured profit: the dataset does not include marketing, distribution, or other costs. Interpret results as associations, not causal effects.

## Repository layout

```text
data/raw/          Downloaded source CSV (not committed)
data/processed/    Cleaned data and cleaning audit
figures/           Charts saved by the analysis script
src/               Reusable data cleaning and analysis code
presentation/      Final presentation outline and story plan
```

## Setup

1. The supplied `tmdb_5000_movies.csv` is included at `data/raw/tmdb_5000_movies.csv`.
2. Create and activate a virtual environment, then install packages:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run the cleaning script to create prepared CSVs and the audit:

   ```bash
   python -m src.clean_data
   ```

4. Run the starter analysis and charts:

   ```bash
   python -m src.analyze
   ```

The script writes a cleaning audit to `data/processed/cleaning_audit.csv`, a prepared file to `data/processed/movies_clean.csv`, and charts to `figures/`.

## Data handling

Raw data is excluded from Git. The analysis records how many rows are missing or have zero budget/revenue before filtering. Financial analyses use records with positive budget and revenue; other analyses should retain available records where possible. The starter code parses genres as JSON and reports malformed or empty values.

## Current status

This is a scaffold, not a completed analysis. Replace TODOs and placeholder interpretations with results from the downloaded dataset. Record the exact row counts, analysis choices, and sources before building final slides.
