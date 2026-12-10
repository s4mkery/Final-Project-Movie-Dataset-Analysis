"""Answer the project questions and save tables and figures."""

from pathlib import Path

import ast
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import spearmanr
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    ConfusionMatrixDisplay,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MultiLabelBinarizer, StandardScaler

from src.clean_data import prepare_movies


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "raw" / "tmdb_5000_movies.csv"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
MIN_GROUP_SIZE = 20


def save_scatter(
    data: pd.DataFrame,
    x: str,
    y: str,
    output_name: str,
    title: str,
    x_label: str,
    y_label: str,
    log_x: bool = False,
    log_y: bool = False,
) -> None:
    """Save a labeled scatterplot, optionally using log scales."""
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=data, x=x, y=y, alpha=0.4, ax=ax)
    if log_x:
        ax.set_xscale("log")
    if log_y:
        ax.set_yscale("log")
    ax.set(title=title, xlabel=x_label, ylabel=y_label)
    fig.tight_layout()
    fig.savefig(FIGURES / output_name, dpi=180)
    plt.close(fig)


def spearman_summary(data: pd.DataFrame, x: str, y: str) -> dict[str, object]:
    """Return Spearman correlation statistics after dropping missing values."""
    paired = data[[x, y]].dropna()
    rho, p_value = spearmanr(paired[x], paired[y])
    return {"x": x, "y": y, "spearman_rho": rho, "p_value": p_value, "n": len(paired)}


def plot_genre_medians(
    rows: pd.DataFrame,
    value_column: str,
    count_name: str,
    output_name: str,
    title: str,
    x_label: str,
) -> pd.DataFrame:
    """Summarize a measure by overlapping genre labels and plot medians."""
    grouped = rows[[value_column, "genre_names"]].explode("genre_names")
    summary = (
        grouped.dropna(subset=["genre_names", value_column])
        .groupby("genre_names")[value_column]
        .agg(median="median", **{count_name: "size"})
        .query(f"{count_name} >= {MIN_GROUP_SIZE}")
        .sort_values("median", ascending=False)
    )
    if summary.empty:
        return summary
    plot_data = summary.reset_index()
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.barplot(data=plot_data, x="median", y="genre_names", color="#b22222", ax=ax)
    ax.set(xlabel=x_label, ylabel="Genre", title=title)
    fig.tight_layout()
    fig.savefig(FIGURES / output_name, dpi=180)
    plt.close(fig)
    return summary


def run_classifier(finance: pd.DataFrame) -> pd.DataFrame:
    """Evaluate a logistic model against a majority-class baseline.

    Candidate features are budget, runtime, release year, and genres. Popularity,
    vote average, vote count, and revenue are excluded because they are observed
    after release or are used to define the target.
    """
    modeling = finance.copy()
    modeling["runtime"] = pd.to_numeric(modeling["runtime"], errors="coerce")
    modeling["log_budget"] = np.log1p(modeling["budget"].clip(lower=0))

    genre_encoder = MultiLabelBinarizer()
    genre_values = genre_encoder.fit_transform(modeling["genre_names"])
    genre_columns = [f"genre_{name}" for name in genre_encoder.classes_]
    genre_features = pd.DataFrame(genre_values, columns=genre_columns, index=modeling.index)
    numeric_features = modeling[["log_budget", "runtime", "release_year"]]
    features = pd.concat([numeric_features, genre_features], axis=1)
    target = modeling["benchmark_hit"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.25,
        random_state=42,
        stratify=target,
    )
    classifiers = {
        "Majority-class baseline": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42),
        ),
    }
    metric_rows: list[dict[str, object]] = []
    fitted_logistic = None
    for name, model in classifiers.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]
        metric_rows.append({
            "model": name,
            "accuracy": accuracy_score(y_test, predictions),
            "balanced_accuracy": balanced_accuracy_score(y_test, predictions),
            "precision": precision_score(y_test, predictions, zero_division=0),
            "recall": recall_score(y_test, predictions, zero_division=0),
            "f1": f1_score(y_test, predictions, zero_division=0),
            "roc_auc": roc_auc_score(y_test, probabilities),
            "test_rows": len(y_test),
        })
        if name == "Logistic regression":
            fitted_logistic = model

    if fitted_logistic is not None:
        fig, ax = plt.subplots(figsize=(6, 5))
        ConfusionMatrixDisplay.from_estimator(
            fitted_logistic,
            X_test,
            y_test,
            display_labels=["Below 2.5x", "At least 2.5x"],
            cmap="Blues",
            ax=ax,
            colorbar=False,
        )
        ax.set_title("Logistic regression: held-out test set")
        fig.tight_layout()
        fig.savefig(FIGURES / "hit_model_confusion_matrix.png", dpi=180)
        plt.close(fig)
    return pd.DataFrame(metric_rows)


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(f"Put tmdb_5000_movies.csv here: {INPUT}")

    sns.set_theme(style="whitegrid", context="talk")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    movies, finance, audit = prepare_movies(INPUT)
    audit.to_csv(PROCESSED / "cleaning_audit.csv", index=False)
    finance.to_csv(PROCESSED / "movies_clean.csv", index=False)

    adjusted_path = PROCESSED / "movies_financial_adjusted.csv"
    if not adjusted_path.exists():
        raise FileNotFoundError(
            f"Adjusted dataset not found at {adjusted_path}.\n"
            "Run 'python -m src.inflation_adjustment' before running analyze."
        )

    finance = pd.read_csv(adjusted_path)
    finance["genre_names"] = finance["genre_names"].apply(
        lambda val: ast.literal_eval(val) if isinstance(val, str) else []
    )

    print("Cleaning audit")
    print(audit.to_string(index=False))
    hit_rate = finance["benchmark_hit"].mean()
    print(f"\n2.5x gross-revenue-to-budget benchmark: {hit_rate:.1%} of finance-complete rows")

    # Question 1: Is budget associated with revenue?
    save_scatter(
        finance, "budget", "revenue", "budget_vs_revenue.png",
        "Movie budgets and revenues", "Budget (dataset-reported; log scale)",
        "Revenue (dataset-reported; log scale)", log_x=True, log_y=True,
    )
    budget_revenue = spearman_summary(finance, "budget", "revenue")

    # Question 2a: Which genres have higher gross-revenue-to-budget medians?
    genre_finance = plot_genre_medians(
        finance, "revenue_budget_multiple", "movie_count",
        "genre_median_multiple.png",
        f"Median gross-revenue-to-budget multiple by genre ({MIN_GROUP_SIZE}+ movies)",
        "Median revenue-to-budget multiple",
    )
    genre_finance.to_csv(PROCESSED / "genre_summary.csv")

    # Question 2b: Which genres have higher audience ratings?
    genre_ratings = plot_genre_medians(
        movies, "vote_average", "movie_count",
        "genre_median_rating.png",
        f"Median audience rating by genre ({MIN_GROUP_SIZE}+ movies)",
        "Median TMDB vote average",
    )
    genre_ratings.to_csv(PROCESSED / "genre_rating_summary.csv")

    # Question 3: Is TMDB popularity associated with revenue or vote count?
    popularity_revenue = spearman_summary(finance, "popularity", "revenue")
    paired_pop_votes = movies.loc[(movies["popularity"] > 0) & (movies["vote_count"] > 0)]
    popularity_votes = spearman_summary(paired_pop_votes, "popularity", "vote_count")
    save_scatter(
        finance.loc[(finance["popularity"] > 0) & (finance["revenue"] > 0)],
        "popularity", "revenue", "popularity_vs_revenue.png",
        "TMDB popularity and revenue", "TMDB popularity (log scale)",
        "Revenue (dataset-reported; log scale)", log_x=True, log_y=True,
    )
    save_scatter(
        paired_pop_votes, "popularity", "vote_count", "popularity_vs_vote_count.png",
        "TMDB popularity and vote count", "TMDB popularity (log scale)",
        "TMDB vote count (log scale)", log_x=True, log_y=True,
    )
    correlation_table = pd.DataFrame([budget_revenue, popularity_revenue, popularity_votes])
    correlation_table.to_csv(PROCESSED / "correlations.csv", index=False)
    for row in correlation_table.to_dict(orient="records"):
        p_label = "<0.001" if row["p_value"] < 0.001 else f"{row['p_value']:.3f}"
        print(
            f"\nSpearman {row['x']} vs {row['y']}: "
            f"rho={row['spearman_rho']:.3f}, p={p_label}, n={row['n']}"
        )

    # Question 4: How have finances and audience ratings changed over time?
    yearly_finance = (
        finance.dropna(subset=["release_year"])
        .groupby("release_year")
        .agg(
            median_budget=("budget", "median"),
            median_revenue=("revenue", "median"),
            movie_count=("budget", "size"),
        )
        .query("movie_count >= 10")
    )
    yearly_finance.to_csv(PROCESSED / "yearly_financial_summary.csv")
    if not yearly_finance.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        yearly_finance[["median_budget", "median_revenue"]].plot(ax=ax)
        ax.set(
            yscale="log",
            xlabel="Release year",
            ylabel="Median dataset-reported amount (log scale)",
            title="Median budget and revenue by year (not inflation-adjusted)",
        )
        fig.tight_layout()
        fig.savefig(FIGURES / "yearly_financials.png", dpi=180)
        plt.close(fig)

    yearly_ratings = (
        movies.dropna(subset=["release_year", "vote_average"])
        .groupby("release_year")
        .agg(median_vote_average=("vote_average", "median"), movie_count=("vote_average", "size"))
        .query("movie_count >= 10")
    )
    yearly_ratings.to_csv(PROCESSED / "yearly_rating_summary.csv")
    if not yearly_ratings.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        yearly_ratings["median_vote_average"].plot(ax=ax)
        ax.set(
            xlabel="Release year",
            ylabel="Median TMDB vote average",
            title="Median audience rating by release year (10+ movies)",
        )
        fig.tight_layout()
        fig.savefig(FIGURES / "yearly_ratings.png", dpi=180)
        plt.close(fig)

    # Optional proposal component: classify the 2.5x benchmark and compare to baseline.
    model_metrics = run_classifier(finance)
    model_metrics.to_csv(PROCESSED / "model_metrics.csv", index=False)
    print("\nHeld-out classification metrics (features: budget, runtime, year, genres)")
    print(model_metrics.round(3).to_string(index=False))
    print(f"\nSaved tables under {PROCESSED.relative_to(ROOT)} and charts under {FIGURES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
