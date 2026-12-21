# College Value API

Predicting expected earnings for US colleges from [College Scorecard](https://collegescorecard.ed.gov/) data, ranking scores that beat (or miss) that expectation. Served through a FastAPI service, backed my Postgres.

> **Status**: In progress


## Motivation Question

Based on the different factors of a college institution, including size, cost, selectivity, type, and student mix, what is the expected earnings, and which schools do better or worse than that?

## Plan

- **Data**: College Scorecard API
- **Storage**: PotgreSQL
- **Modeling**: scikit-learn baseline, then LightGBM or XGBoost, with SHAP explanations
- **Serving**: FastAPI
- **Packaging and CI**: Docker, pytest, GitHub Actions

## Checklist

- [x] Repo creation
- [ ] API key
- [ ] First request
- [ ] Data pull script with pagination and caching
- [ ] Clean data
- [ ] Load cleaned data into Postgres
- [ ] EDA
- [ ] Baseline and gradient boosting models
- [ ] FastAPI endpoints and tests
- [ ] Dockerized, CI passing, demo deployed
- [ ] Final writeup (results, limitations, etc.)

## Results
To be added once results have obtained

## Data 
U.S. Department of Education, College Scorecard (institution-level data)


## Setup 
To be added as progress is made

## Project Structure
Will be updated
