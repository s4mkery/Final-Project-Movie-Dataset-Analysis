## TMDB 5000 Movie Dataset Analysis

# Project Overview
This project analyzes the TMDB 5000 Movie Dataset to investigate factors associated with movie success, audience engagement, and financial performance. The dataset contains information for 4,803 films, including budget, revenue, genres, popularity, release date, audience ratings, and vote counts.

## Research Questions
Is a larger movie budget associated with higher revenue?
Do genres differ in revenue-to-budget multiples or audience ratings?
Is TMDB popularity associated with revenue or vote count?
How have budgets, revenues, and ratings changed over time?

## Stakeholder Relevance
Understanding the factors associated with movie success can benefit several stakeholders:

Movie studios by informing production and investment decisions.
Investors and producers by helping evaluate financial risk and expected returns.
Marketing teams by examining how popularity relates to revenue and audience engagement.
Distributors and streaming services by identifying genres and characteristics associated with stronger financial performance.

## Financial Success Benchmark
Movies were classified as financially successful when:

Revenue / Budget ≥ 2.5
The 2.5× benchmark is a commonly cited industry rule of thumb used to approximate break-even performance, accounting for marketing costs, distribution expenses, and theater revenue sharing. This benchmark is an estimate rather than a direct measure of profit because the dataset does not include all production and distribution costs.

## Data Cleaning
Original dataset:

4,803 movies
Cleaning results:

## Measure	Count
Rows loaded	4,803
Rows with zero or missing budget	1,037
Rows with zero or missing revenue	1,427
Rows retained for budget/revenue analysis	3,229
Rows with unparseable release date	1
Rows with no parsed genres	28
Movies with missing or zero budget and revenue values were removed from financial analyses to preserve data integrity.

## Methodology
### Data Preparation
Removed rows with missing or zero budget and revenue values.
Parsed genre information from JSON-formatted strings.
Extracted release years from release dates.
Created a binary target variable representing financial success using the 2.5× benchmark.

### Exploratory Data Analysis
Budget vs. Revenue
Popularity vs. Revenue
Popularity vs. Vote Count
Genre-based financial performance
Genre-based audience ratings
Financial and rating trends over time
Statistical Analysis
Relationships between variables were evaluated using Spearman correlation coefficients.

## Classification Model
A logistic regression model was trained to classify movies as:

Hit (Revenue/Budget ≥ 2.5)
Flop (Revenue/Budget < 2.5)
Features included:

Budget
Runtime
Release Year
Genre indicators
Performance was compared against a majority-class baseline model.

# Key Findings
## Question 1: Budget vs Revenue
Spearman correlation: ρ = 0.679
p-value: < 0.001
Higher budgets were strongly associated with higher revenues, although large budgets did not guarantee financial success.

## Question 2: Genre Performance
Genres showed meaningful differences in financial performance.

Highest median revenue-to-budget multiples included:

### Documentary
Music
Horror
Animation
Family
Lowest median revenue-to-budget multiples included:

# Western
History
Crime

## Question 3: Popularity Relationships
Popularity vs Revenue:

Spearman correlation: ρ = 0.703
p-value: < 0.001
Popularity vs Vote Count:

Spearman correlation: ρ = 0.958
p-value: < 0.001
Popularity was strongly associated with both box-office revenue and audience engagement.

## Question 4: Trends Over Time
Median budgets and revenues generally increased over time. Comparisons between inflation-adjusted and non-adjusted analyses showed that inflation explains part, but not all, of the observed growth.

### Classification Model Results
Model	Accuracy
Majority-Class Baseline	53.0%
Logistic Regression	59.8%
The logistic regression model outperformed the baseline and demonstrated moderate predictive ability, suggesting that movie success is influenced by factors beyond those included in the dataset.

## Repository Structure
data/raw/              Raw TMDB movie dataset
data/processed/        Cleaned datasets and summary tables
figures/               Generated visualizations
presentation/          Final presentation materials
clean_data.py          Data cleaning pipeline
analyze.py             Statistical analysis and visualization code
inflation_adjustment.py Inflation-adjusted financial analysis
requirements.txt       Project dependencies

## Running the Project
Install dependencies:

pip install -r requirements.txt
Run data cleaning:

python clean_data.py
Run analysis:

python analyze.py
Run inflation adjustment analysis:

python inflation_adjustment.py

## Conclusions
Movie success is associated with several measurable factors, including budget, popularity, and genre. While larger budgets and higher popularity tend to correspond with greater revenues, profitability remains difficult to predict perfectly. The findings demonstrate that financial success in the film industry depends on multiple interacting factors rather than any single characteristic.



