# ADR-0002: Polars as the primary data processing tool

## Context

The PLFS person file alone is about 364 MB (over a million rows), and my pipeline also
joins household, census, housing, age-group and language tables. It has to run on my
laptop and in CI. The libraries I depend on differ: GeoPandas is built on pandas, and
scikit-learn expects NumPy arrays or pandas frames.

## Options considered

1. **pandas only.** It has the largest ecosystem, but it uses more memory and is slower on
   my larger files.
2. **Polars first, pandas only at boundaries.** Lazy evaluation, parallel execution and
   lower memory use. I chose this.
3. **DuckDB or SQL first.** It is powerful, but it would split my pipeline between SQL and
   Python when one dataframe API is simpler for me to test.
4. **Spark.** It is far more than my data size needs.

## Decision

- I will write ingestion, cleaning, joins and feature engineering in Polars, using lazy
  scans for large files.
- I will use pandas only where a library requires it (GeoPandas, some plotting and
  scikit-learn code), through explicit conversion functions at module boundaries.
- I will store data between pipeline layers (raw, clean, master) as Parquet.
- I will validate tables with Pandera schemas.

## Consequences

- Easier: faster runs, lower memory use and one consistent dataframe style.
- Harder: there are fewer online examples than for pandas, and I must keep conversion
  points small and tested so types and missing values survive the crossing.
- Reading raw Excel and CSV files depends on extra packages (fastexcel, openpyxl, xlrd).
  Code columns must be read as text, or values like "03" silently become
