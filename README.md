# AgriTwin AI

Madhya Pradesh soybean and wheat research prototype. Open [mandi comparison](web/mandi_comparison.html) or [what-if simulator](web/what_if.html) locally in a browser. Both accept user inputs. The simulator uses historical rainfall coefficients from reports/metrics/weather_stats.csv and displays the range implied by their confidence intervals. This is a sensitivity analysis, with no causal interpretation or live price feed.

## Coverage

The dashboard replays 2012�2013 yield and risk estimates for MP districts with sufficient history. Custom predictions use the same MP-trained models. Mandi forecasts use historical MP prices. The profit calculator accepts user-entered prices and costs, with rainfall sensitivity estimated from MP data. Sentinel-2 coverage is limited to 20�27� N and 74�83� E, a rectangle that extends beyond the state boundary.

## Google sign-in

Create a Google OAuth web client with the exact authorized redirect URI **http://127.0.0.1:8014/api/account/callback**. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in the ignored local .env file or the shell before running Docker Compose. For HTTPS hosting set AGRITWIN_ORIGIN to the public origin and register its matching callback. Keep secrets outside Git. For local Python runs, export the variables in the shell.

The first verified Google login creates a profile. Sessions expire after seven days. The Docker volume farmers stores profiles and farms across container replacements. Local Python runs use private/farmers.sqlite3. Run **python -m backend.test_account** for isolated account checks with a simulated Google response.

For Vercel production, configure the Google web client with the HTTPS callback and store the OAuth keys and AGRITWIN_ORIGIN in production environment variables. Connect Neon with DATABASE_URL or DATABASE_URL_UNPOOLED. Account storage uses PostgreSQL on Vercel and the local SQLite database in Docker. The databases are independent.

## Local dashboard

Run **docker compose up -d --build** from the repository root. Open the [dashboard](http://127.0.0.1:8014/) or [FastAPI docs](http://127.0.0.1:8014/docs). Set AGRITWIN_PORT to use another local port. The Sentinel-2 map requires internet access.

Run **docker compose exec agritwin python -m backend.test_api** for API checks. For browser checks, install Playwright with **python -m pip install playwright**, then run **python tests/dashboard.py** with Chrome installed. Set AGRITWIN_URL for a custom dashboard URL. Stop the deployment with **docker compose down**.

## Project progress

| Area | Output |
|---|---|
| Sources | Crop, weather and market archives, district coverage |
| Integration | [Seasonal integration](docs/seasonal_panel.md) |
| Exploration | [Weather analysis](reports/figures/weather_yield.png) and [market trends](reports/figures/mandi_trends.png) |
| Features | [Prediction features](docs/yield_features.md) |
| Yield | [Yield forecasts](reports/metrics/yield_models_metrics.csv) and [rolling validation](reports/metrics/yield_trends_metrics.csv) |
| Risk | [Yield decline risk](reports/metrics/climate_risk_metrics.csv) |
| Prices | [Historical price forecasts](docs/mandi_forecasts.md) |
| Web tools | Profit comparison and scenario analysis |

The district historical yield baseline performed best in rolling validation. The risk models missed the 2013 soybean decline. The price archive ends in June 2017. These results require validation on newer data before use for decisions.

## Reproduction

Install the research dependencies with **python -m pip install -r requirements-research.txt**. Run scripts from the repository root. Raw inputs and generated outputs are included.

```bash
python scripts/collect.py
python scripts/prepare.py
python scripts/district_weather.py
python scripts/seasonal_panel.py
python scripts/explore.py
python scripts/sensitivity.py
python scripts/yield_features.py
python scripts/yield_models.py
python scripts/yield_trends.py
python scripts/climate_risk.py
python scripts/mandi_forecasts.py
```

Run each matching chart script after its model. See [raw inputs](data/raw), [processed data](data/processed), [features](data/features), [models](models), [reports](reports) and [web tools](web).

## Source notes

Existing source files are reused. The 30 commodity-year CSVs, data/raw/crops/crop.csv and 51 NASA JSON responses are original downloads.

## Crop
https://github.com/ritveek19/EDA_CropProduction
data/processed/mp_yield.csv uses district, crop, season and reported crop year. Excluded 150 Whole Year records to avoid overlap with seasonal records. 2,220 rows across 51 district names. Two missing yields retained. The CSV lacks unit metadata. Production in tonnes and area in hectares are working assumptions consistent with the government crop catalog. Yield is their ratio. Check district boundary changes before comparing years.

## Weather
https://power.larc.nasa.gov/docs/services/api/temporal/daily/
data/processed/mp_weather.csv contains daily maximum and minimum temperature in Celsius and corrected precipitation in mm/day. Each district label represents one approximate city coordinate in scripts/collect.py. NASA POWER uses local solar time. All 51 points have 7,670 days each with no missing values. Aggregate only up to the prediction cutoff. Rabi can span calendar years.

## Markets
https://github.com/iancovert/Agmarknet
data/processed/mp_mandi.csv retains source rows. Prices in INR per quintal, arrivals in tonnes. Filter valid_price then remove exact duplicates before analysis. 526,556 rows, 522,724 pass price/date checks, 522,696 after exact deduplication. Check market and variety before aggregation. Kabuli Chana is a specific chickpea type. Keep separate from aggregate Gram. The archive ends in June 2017.

## Feasibility
2008–2013 is the shared calendar window. Weather coverage spans all 51 historical district names. Check missing district-years and align crop seasons to market dates before joining. Do not multiply annual yields by daily market rows for training.

## Farmer accounts

[Google login and farm registration](docs/farmer_portal.md) use the portal and supabase folders. The hosted project requires configuration.

## Backend

[FastAPI setup and endpoints](docs/api.md)
