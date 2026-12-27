# Madhya Pradesh seasonal panel

Run python scripts/seasonal_panel.py from repository root with pandas installed. Inputs are ../data/processed/district_yields.csv, ../data/processed/mp_weather.csv and ../data/processed/mp_mandi.csv. See README.md for provenance.

## Season alignment

The key is district, crop, crop year and season. The recorded crop year is interpreted as the starting year. Soyabean uses June 1 through October 31. Wheat uses October 1 through March 31 of the next calendar year. These fixed windows approximate the crop calendar and may differ from actual sowing and harvest dates. The 100 Whole Year records for 2009 are in ../data/processed/annual_2009.csv.

## Weather and prices

Weather is from one NASA POWER point per district. Rain is summed in mm. Temperatures are in Celsius. Dry and hot day counts use descriptive thresholds of less than 1 mm precipitation and at least 35 C maximum temperature.

The script normalizes five district spellings, validates price order, and removes exact duplicates. It calculates the median modal price across varieties within each market-day, then the median across markets for each district-day. The seasonal median and quartiles use these daily values in INR per quintal. Each quoted day has equal weight. Price coverage is quoted days divided by calendar days, including weekends. The price describes trading during the season, potentially including previous harvests.

## Outputs

../data/processed/mp_seasons.csv retains all 1,504 seasonal crop rows, including two missing yields. The price status identifies seasons before the archive, partial archive coverage, missing quotes and available quotes. ../data/processed/mp_complete.csv includes 427 rows with yield, complete weather, a season inside the archive and at least one quote day. Inspect price_days before analysis. The 48 partial wheat seasons retain January to March 2008 quotes in the full panel.

For forecasting, use observations available by the prediction date. Full-season weather, price summaries and production are retrospective. Production is part of the yield calculation. Historical district boundaries and market composition can vary.
