# TMDB 5000 Movie Dataset Analysis

## Project Overview

This project analyzes the TMDB 5000 Movie Dataset to investigate factors associated with movie success, audience engagement, and financial performance. The dataset contains information for 4,803 films, including budget, revenue, genres, popularity, release date, audience ratings, and vote counts.

## Repository Structure

```text
data/
├── raw/                 Source dataset
└── processed/           Prepared data and cleaning audit
figures/                 Generated charts
presentation/            Presentation outline and results notes
src/
├── clean_data.py        Data cleaning pipeline
└── analyze.py           Statistical analysis and visualizations
requirements.txt         Project dependencies
```

> The draft also references `inflation_adjustment.py`. Add that file to the repository before using the corresponding command below.

## Research Questions

1. Is a larger movie budget associated with higher revenue?
2. Do genres differ in revenue-to-budget multiples or audience ratings?
3. Is TMDB popularity associated with revenue or vote count?
4. How have budgets, revenues, and ratings changed over time?

## Stakeholder Relevance

Understanding factors associated with movie success may help:

- **Movie studios** inform production and investment decisions.
- **Investors and producers** evaluate financial risk and potential returns.
- **Marketing teams** examine how popularity relates to revenue and audience engagement.
- **Distributors and streaming services** identify genres and characteristics associated with stronger financial performance.

## Financial Success Benchmark

A movie is labeled a **hit** when:

```text
Revenue / Budget ≥ 2.5
```

The 2.5× benchmark is a commonly cited theatrical break-even rule of thumb. It is an estimate, not a direct measure of profit: the dataset does not include all production, marketing, distribution, and exhibition costs. The project applies the threshold to recorded gross revenue and budget, so results should be interpreted as a gross-revenue-to-budget comparison.

**Reference:** Lang, B. (2024, November 22). [Backing Dwayne Johnson’s $250 Million Christmas Movie ‘Red One’ Made Sense During the Streaming Wars. Now, Not So Much](https://au.variety.com/2024/film/features/red-one-flop-dwayne-johnson-budget-18718/). *Variety*.

## Data Cleaning

The original dataset contains **4,803 movies**. Financial analyses retain movies with positive budget and revenue values.

| Cleaning measure | Count |
|---|---:|
| Rows loaded | 4,803 |
| Rows with zero or missing budget | 1,037 |
| Rows with zero or missing revenue | 1,427 |
| Rows retained for budget/revenue analysis | 3,229 |
| Unique rows excluded from financial analysis | 1,574 |
| Rows with unparseable release date | 1 |
| Rows with no parsed genres | 28 |

The budget and revenue counts overlap, so they do not add up to the unique number of excluded rows. The cleaning pipeline parses genre information from JSON-formatted strings and extracts release years from release dates. Movies retained after the temporal filter (1980–2016): **3,026**.

## Methodology

### Data Preparation

- Removed rows with missing or zero budget and revenue values from financial analyses.
- Parsed genre information from JSON-formatted strings.
- Extracted release years from release dates.
- Created a binary target variable using the 2.5× benchmark.

### Exploratory Data Analysis

The analysis includes:

- Budget vs. revenue
- Popularity vs. revenue
- Popularity vs. vote count
- Genre-based financial performance
- Genre-based audience ratings
- Financial and rating trends over time

### Statistical Analysis

Relationships between numeric variables were evaluated using **Spearman correlation coefficients**. Genre and yearly comparisons use medians to reduce the influence of highly skewed values.

## Classification Model

A logistic regression model classifies movies as:

- **Hit:** revenue / budget ≥ 2.5
- **Flop:** revenue / budget < 2.5

The model uses budget, runtime, release year, and genre indicators. Its performance is compared against a majority-class baseline.

## Key Findings

### 1. Budget vs. Revenue

- **Spearman correlation:** ρ = 0.679
- **p-value:** < 0.001

Higher budgets were strongly associated with higher revenues, although a large budget did not guarantee high revenue.

### 2. Genre Performance

Genres differed in median revenue-to-budget multiples and audience ratings.

Genres with high median revenue-to-budget multiples included **Documentary, Music, Horror, Animation, and Family**. Genres with lower medians included **Western, History, and Crime**.

Genre categories overlap because a movie can be assigned more than one genre.

### 3. Popularity Relationships

| Relationship | Spearman correlation | p-value |
|---|---:|---:|
| Popularity vs. revenue | ρ = 0.703 | < 0.001 |
| Popularity vs. vote count | ρ = 0.958 | < 0.001 |

Popularity was strongly associated with both revenue and vote count. These correlations describe relationships in the dataset and do not establish cause and effect.

### 4. Trends Over Time

Median budgets and revenues generally increased over time. Comparisons between inflation-adjusted and non-adjusted analyses suggest that inflation explains part, but not all, of the observed growth.

Financial values should be interpreted cautiously because the dataset’s currency and revenue coverage may not be consistent across all films and years.

## Classification Model Results

| Model | Accuracy |
|---|---:|
| Majority-class baseline | 53.0% |
| Logistic regression | 59.8% |

The logistic regression model outperformed the baseline on the held-out test set. Its predictive ability is modest, suggesting that movie outcomes depend on factors beyond those included in the dataset.

## Running the Project

From the repository root, install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run data cleaning:

```bash
python -m src.clean_data
```

Run the analysis:

```bash
python -m src.analyze
```

If `inflation_adjustment.py` is present in the repository root, run it with:

```bash
python inflation_adjustment.py
```

The analysis saves prepared data and audit tables under `data/processed/` and charts under `figures/`.

## Conclusions

Movie success is associated with several measurable factors, including budget, popularity, and genre. Larger budgets and higher popularity tend to correspond with greater revenue, but they do not guarantee financial success. The findings suggest that movie outcomes depend on multiple interacting factors rather than a single characteristic.

## Limitations

- The 2.5× benchmark is a rough proxy and does not measure net profit.
- Financial analyses exclude movies with zero or missing budget or revenue.
- Genre categories overlap.
- Financial comparisons over time may be affected by inflation and inconsistent currency reporting.
- The reported relationships are descriptive and do not demonstrate causation.
- The classifier’s performance is an initial estimate from a single train/test split.
