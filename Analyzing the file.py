"""Run the starter TMDB analysis and save reproducible figures."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy.stats import spearmanr

from src.clean_data import prepare_movies


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "raw" / "tmdb_5000_movies.csv"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(f"Download the dataset and place it here: {INPUT}")

    sns.set_theme(style="whitegrid", context="talk")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    movies, finance, audit = prepare_movies(INPUT)
    audit.to_csv(PROCESSED / "cleaning_audit.csv", index=False)
    finance.to_csv(PROCESSED / "movies_clean.csv", index=False)

    print("Cleaning audit")
    print(audit.to_string(index=False))
    print(f"\n2.5x gross-revenue-to-budget benchmark: {finance['benchmark_hit'].mean():.1%} of finance-complete rows")

    # Question 1: budget and revenue move together? Use log axes because both are highly skewed.
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=finance, x="budget", y="revenue", alpha=0.45, ax=ax)
    ax.set(xscale="log", yscale="log", xlabel="Budget (Dataset-reported amounts, dataset values)", ylabel="Revenue (Dataset-reported amounts, dataset values)",
           title="Movie budgets and revenues")
    fig.tight_layout()
    fig.savefig(FIGURES / "budget_vs_revenue.png", dpi=180)
    plt.close(fig)

    # Question 2: compare genre medians to reduce sensitivity to blockbusters.
    genre_rows = finance[["revenue_budget_multiple", "genre_names"]].explode("genre_names")
    genre_summary = (genre_rows.dropna(subset=["genre_names"])
                     .groupby("genre_names")["revenue_budget_multiple"]
                     .agg(median_multiple="median", movie_count="size")
                     .query("movie_count >= 20")
                     .sort_values("median_multiple", ascending=False))
    genre_summary.to_csv(PROCESSED / "genre_summary.csv")
    if not genre_summary.empty:
        fig, ax = plt.subplots(figsize=(10, 7))
        sns.barplot(data=genre_summary.reset_index(), x="median_multiple", y="genre_names", color="#b22222", ax=ax)
        ax.set(xlabel="Median revenue-to-budget multiple", ylabel="Genre",
               title="Median gross-revenue-to-budget multiple by genre (20+ movies)")
        fig.tight_layout()
        fig.savefig(FIGURES / "genre_median_multiple.png", dpi=180)
        plt.close(fig)

    # Question 3: Spearman correlation describes rank association, not causation.
    paired = finance[["popularity", "revenue"]].dropna()
    rho, p_value = spearmanr(paired["popularity"], paired["revenue"])
    print(f"\nSpearman popularity/revenue association: rho={rho:.3f}, p={p_value:.3g}, n={len(paired)}")

    # Question 4: raw dollars are not inflation-adjusted; label and discuss that limitation.
    yearly = (finance.dropna(subset=["release_year"])
              .groupby("release_year")
              .agg(median_budget=("budget", "median"), median_revenue=("revenue", "median"),
                   median_vote_average=("vote_average", "median"), movie_count=("budget", "size"))
              .query("movie_count >= 10"))
    yearly.to_csv(PROCESSED / "yearly_summary.csv")
    if not yearly.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        yearly[["median_budget", "median_revenue"]].plot(ax=ax)
        ax.set(yscale="log", xlabel="Release year", ylabel="Median amount (USD, log scale)",
               title="Median budget and revenue by release year (not inflation-adjusted)")
        fig.tight_layout()
        fig.savefig(FIGURES / "yearly_financials.png", dpi=180)
        plt.close(fig)

    print(f"\nSaved outputs under {PROCESSED.relative_to(ROOT)} and {FIGURES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
