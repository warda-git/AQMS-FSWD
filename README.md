
# AQMS - Air Quality Monitoring System

## Project Overview

AQMS is a Full Stack Web Development semester project
designed to support air quality monitoring, historical AQI
analysis, city comparisons and AQI forecasting in Pakistan.

Course Instructor: Hafiz Obaid Ullah
Deliverable 03: Backend, Connected Database and Jira Integration

## Team Members

1. Warda Aslam (242441)
   Database Development and Machine Learning

2. Samra Kalwar (241942)
   FastAPI Backend Development and API Integration

3. Nawal Fateh (242211)
   Frontend Development and API Integration

## Technology Stack

- Python
- PostgreSQL
- SQLAlchemy ORM
- Scikit-learn
- Ridge Regression
- NumPy
- Matplotlib
- Pytest
- GitHub Actions

FastAPI backend endpoints and frontend integration
are coordinated with the respective team members.

## Database Schema

The database contains 13 SQLAlchemy ORM tables:

1. provinces
2. regions
3. cities
4. users
5. aqi_readings
6. forecasts
7. favorite_cities
8. alert_rules
9. alert_history
10. incident_reports
11. resource_requests
12. feedback
13. advisories

The schema includes primary keys, foreign keys,
unique constraints and validation checks.

## Database Setup

### Install Python dependencies

Run the following command from the project root:

    python -m pip install -r requirements.txt

### Configure database

Copy .env.example to .env.

For PostgreSQL, configure:

    DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/aqms_db

Create the PostgreSQL database before running the seed command.

For simple local development, SQLite is also supported.

Do not commit real passwords or API tokens to GitHub.

### Create tables and seed cities

    python -m app.seed

The seed script adds:

- 4 provinces / administrative territories
- 6 regions
- 8 cities

## User and Favorite City Management

The CRUD module supports:

- Creating users
- Finding users by ID or email
- Email normalization
- Preventing duplicate users
- Adding favorite cities
- Listing favorite cities
- Preventing duplicate favorites
- Removing favorite cities

These operations have been tested with PostgreSQL.

## Historical AQI Data

A third-party public Lahore AQI dataset is used
for historical evaluation.

Source:
https://github.com/ManoFayyaz/Lahore_Aqi_Repo

The dataset contains historical AQI observations.

Cleaning includes:

- Parsing timestamps
- Removing invalid AQI values
- Deduplicating hourly observations
- Handling short missing-hour gaps
- Selecting a suitable continuous period

The source timestamps do not specify a timezone.
Asia/Karachi is assumed during processing.

Generate historical evaluation data:

    python -m app.real_aqi_evaluation

Import cleaned observations:

    python -m app.data_import --file results/real_lahore_data.csv

A GitHub Actions test successfully imported
1,916 historical observations into temporary PostgreSQL.

A repeated import skipped all 1,916 duplicate records.

This is third-party historical data, not a verified
live WAQI data feed.

## Machine Learning Forecasting

Algorithm: Ridge Regression

Library: Scikit-learn

Features:

- Previous AQI values
- Lagged AQI readings
- Hour-of-day sine and cosine values

The model supports generating 24-hour or 48-hour
forecasts when sufficient continuous data is available.

The database forecasting function requires at least
96 consecutive hourly AQI readings.

Evaluation uses chronological training and testing
rather than a random split.

### Historical Lahore Evaluation Results

Valid source records: 6,666
Training samples: 1,515
Testing samples: 379

Ridge Regression:
MAE: 11.855
RMSE: 17.641

Persistence baseline:
MAE: 14.454
RMSE: 20.063

These metrics measure one-hour-ahead predictions,
not independently verified 24-hour or 48-hour accuracy.

### Generated Outputs

- real_lahore_metrics.json
- real_lahore_data.csv
- real_lahore_forecast.csv
- real_lahore_forecast.png

Generated files are available as GitHub Actions artifacts.

## Automated Testing

Testing covers:

- ORM tables
- User and favorites CRUD
- Database constraints
- Foreign keys
- City AQI history
- Map data queries
- Multi-city comparisons
- Forecast database storage
- Invalid forecast durations
- Unknown cities
- Insufficient historical observations
- 24-hour and 48-hour forecast generation

Latest verified result: 19 tests passed.

GitHub Actions automatically runs the configured tests.

Test evidence:
https://github.com/warda-git/AQMS-FSWD/actions

## Known Limitations

1. Historical AQI data comes from a third-party source.

2. The source timestamp timezone is assumed.

3. Missing observations limit usable continuous periods.

4. The reported MAE and RMSE are one-hour-ahead metrics.

5. Multi-step forecasts may accumulate prediction errors.

6. The 48-hour forecast graph is a historical demonstration.

7. Live WAQI integration and FastAPI endpoint testing
   require backend team integration.

8. Frontend charts require integration with the
   backend API.

9. GitHub Actions PostgreSQL instances are temporary.
   They are not permanent production databases.

## Collaboration

Project tasks and progress are tracked in Jira.

Project repository:
https://github.com/warda-git/AQMS-FSWD

Database, machine learning, backend and frontend
modules are developed collaboratively by the team.
