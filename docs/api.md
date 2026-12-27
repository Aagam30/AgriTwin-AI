# AgriTwin API

From the repository root run python -m pip install -r requirements.txt, then python -m uvicorn backend.main:app. Open http://127.0.0.1:8000/docs for interactive requests. Run python -m backend.test_api for smoke tests.

- GET /api/yield and /api/risk accept crop (Soyabean or Wheat), district and year (2012 or 2013). These replay archived features. Missing history returns 422.
- POST /api/predict accepts crop, weather (90 daily objects with rain_mm, min_c and max_c in chronological order from June 1 for soybean or October 1 for wheat), and prior_yields_kg_ha (two or three available yields from years t-2 through t-4). Soybean uses historical mean and wheat uses Ridge. Logistic risk estimates the probability of at least a 20% decline. The estimates have limited validation and must not trigger alerts.
- GET /api/mandi accepts crop, horizon (7, 15 or 30) and optional market. These are archived forecasts from 2017 with their own origin dates, in INR per quintal.
- POST /api/profit accepts crop, area_ha, yield_kg_ha, rain_mm, price_rs_q, cultivation_rs, transport_rs and commission_pct. Optional percentage changes are relative to the starting values. Rainfall sensitivity uses the historical regression interval and does not imply causality.

The API is stateless and has no account integration. Use the trusted model files distributed with this repository.

Open http://127.0.0.1:8000/ for the bilingual dashboard. GET /api/districts serves the historical district list. The dashboard uses same-origin requests and needs no separate frontend server.

GET /api/ndvi accepts lat, lon and optional end (YYYY-MM-DD). It selects a Sentinel-2 L2A scene from the preceding month via Earth Search, reads 10 m red and NIR reflectance with STAC scale and offset, and retains SCL classes 4 and 5 using nearest-neighbor 20 m masking. The 400 m square is aligned to the cloud-mask grid. Null pixels are excluded from the mean. The dashboard provides a sample location and historical date. This is vegetation monitoring, not a field boundary or disease diagnosis.

POST /api/assistant accepts a question string up to 350 characters and returns detected topics. Local character n-gram matching and bilingual phrases route questions. The dashboard renders answers from selected API results in the active language. It requests the relevant market horizon and prompts users to calculate profit or load imagery first. This is a scoped assistant without a generative service.
