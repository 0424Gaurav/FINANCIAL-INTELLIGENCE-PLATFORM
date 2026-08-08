# Sprint 1 Data Foundation

This directory is the root of the Sprint 1 project for building the initial ETL foundation and SQLite database for the NIFTY 100 data pipeline.

## Structure
- src/etl/: ETL modules for normalization, validation, and loading
- db/: SQLite schema definition
- tests/etl/: unit tests for the ETL helpers
- output/: generated audit and validation reports
- notebooks/: exploratory SQL and analysis notebooks

## Commands
- make test
- make load
- make report
