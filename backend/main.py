from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from backend.satellite import router as satellite_router
from backend.account import router as account_router
from backend.assistant import router as assistant_router
from pydantic import BaseModel, ConfigDict, Field, model_validator
from scripts.yield_features import features

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="AgriTwin AI", version="1.0")
Crop = Literal["Soyabean", "Wheat"]
Positive = Annotated[float, Field(gt=0, le=1e8)]
Cost = Annotated[float, Field(ge=0, le=1e10)]
Change = Annotated[float, Field(ge=-100, le=1000)]

@lru_cache
def table(path):
    return pd.read_csv(ROOT / path)

@lru_cache
def model(path):
    return joblib.load(ROOT / "models" / path)

def score(crop, row):
    risk = model(f"risk/climate_risk_{crop}_Logistic.joblib")
    x = pd.DataFrame([row], columns=risk["columns"])
    probability = risk["model"].predict_proba(x)[0, 1]
    if crop == "Soyabean":
        artifact = model("yield/Soyabean_90_History.joblib")
        prediction = artifact["model"].transform(pd.DataFrame([row], columns=artifact["inputs"]))[0, 0]
        method = "historical_mean"
    else:
        artifact = model("yield/Wheat_90_Ridge.joblib")
        prediction = artifact["model"].predict(pd.DataFrame([row], columns=artifact["inputs"]))[0]
        method = "ridge"
    return {"crop":crop, "day":90, "yield_kg_ha":round(float(prediction),2),
            "yield_method":method, "decline_probability":round(float(probability),6),
            "decline_threshold_pct":20, "risk_method":"logistic",
            "risk_validated_for_alerts":False, "risk_training_end":risk["train_end"],
            "yield_training_end":artifact["train_end"]}

def archive(crop, district, year):
    data = table("data/features/yield_features.csv")
    rows = data[(data.crop == crop) & (data.district == district.strip().upper()) & (data.year == year)]
    if rows.empty:
        raise HTTPException(404, "No district-season record")
    row = rows.iloc[0]
    if row.prior_yield_count < 2:
        raise HTTPException(422, "At least two historical yields required")
    return {**score(crop,row), "district":row.district, "year":year, "cutoff":row.cutoff,
            "source":"historical_replay"}

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/api/yield")
def yield_estimate(crop:Crop, district:str, year:int = Query(2013,ge=2012,le=2013)):
    return archive(crop,district,year)

@app.get("/api/risk")
def climate_risk(crop:Crop, district:str, year:int = Query(2013,ge=2012,le=2013)):
    result = archive(crop,district,year)
    return {k:v for k,v in result.items() if not k.startswith("yield_")}

class Weather(BaseModel):
    model_config = ConfigDict(extra="forbid",allow_inf_nan=False)
    rain_mm:float = Field(ge=0,le=2000)
    max_c:float = Field(ge=-50,le=65)
    min_c:float = Field(ge=-50,le=65)

    @model_validator(mode="after")
    def check_temperatures(self):
        if self.min_c > self.max_c:
            raise ValueError("Minimum exceeds maximum")
        return self

class Forecast(BaseModel):
    model_config = ConfigDict(extra="forbid",allow_inf_nan=False)
    crop:Crop
    weather:list[Weather] = Field(min_length=90,max_length=90)
    prior_yields_kg_ha:list[Positive] = Field(min_length=2,max_length=3)

@app.post("/api/predict")
def predict(body:Forecast):
    daily = pd.DataFrame([w.model_dump() for w in body.weather]).rename(
        columns={"rain_mm":"PRECTOTCORR","max_c":"T2M_MAX","min_c":"T2M_MIN"})
    row = features(daily)
    history = pd.Series(body.prior_yields_kg_ha)
    row.update(prior_yield_count=len(history),prior_yield_mean=history.mean(),prior_yield_std=history.std())
    return {**score(body.crop,row),"source":"provided_observations"}

@app.get("/api/mandi")
def mandi(crop:Crop, horizon:int=7, market:str|None=None):
    if horizon not in (7,15,30):
        raise HTTPException(422,"Horizon must be 7, 15 or 30 days")
    data = table("reports/predictions/mandi_forecasts_selected.csv")
    rows = data[(data.crop == crop) & (data.horizon == horizon)]
    if market:
        rows = rows[rows.market == market.strip().upper()]
    if rows.empty:
        raise HTTPException(404,"Market unavailable")
    return {"crop":crop,"horizon_days":horizon,"source":"historical_archive","unit":"INR/quintal",
            "forecasts":rows[["market","origin","target_date","model","forecast","backtest_mae"]].round(2).to_dict("records")}

class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid",allow_inf_nan=False)
    crop:Crop
    area_ha:Positive
    yield_kg_ha:Positive
    rain_mm:float = Field(ge=0,le=10000)
    price_rs_q:Positive
    cultivation_rs:Cost
    transport_rs:Cost
    commission_pct:float = Field(ge=0,le=100)
    rain_change_pct:Change=0
    yield_change_pct:Change=0
    price_change_pct:Change=0
    cultivation_change_pct:Change=0
    transport_change_pct:Change=0
    commission_change_pct:Change=0

@app.post("/api/profit")
def profit(body:Scenario):
    b=body
    def calc(yield_ha,price,cost,transport,rate):
        quantity=b.area_ha*yield_ha/100
        gross=quantity*price
        return {"yield_kg_ha":round(yield_ha,2),"quantity_q":round(quantity,2),
                "gross_rs":round(gross,2),"profit_rs":round(gross*(1-rate/100)-cost-transport,2)}
    original=calc(b.yield_kg_ha,b.price_rs_q,b.cultivation_rs,b.transport_rs,b.commission_pct)
    rate=b.commission_pct*(1+b.commission_change_pct/100)
    if rate>100:
        raise HTTPException(422,"Commission exceeds 100%")
    stats=table("reports/metrics/weather_stats.csv")
    rain=stats[(stats.crop==b.crop)&(stats.variable=="rain100")].iloc[0]
    def simulate(slope):
        y=max(0,b.yield_kg_ha+slope*b.rain_mm*b.rain_change_pct/10000)*(1+b.yield_change_pct/100)
        return calc(y,b.price_rs_q*(1+b.price_change_pct/100),
                    b.cultivation_rs*(1+b.cultivation_change_pct/100),
                    b.transport_rs*(1+b.transport_change_pct/100),rate)
    changed=simulate(rain.estimate)
    return {"original":original,"changed":changed,"profit_change_rs":round(changed["profit_rs"]-original["profit_rs"],2),
            "rain_sensitivity_rs":sorted(simulate(s)["profit_rs"] for s in (rain.low,rain.high))}

@app.get("/api/districts")
def districts():
    return table("data/processed/points.csv").district.tolist()

app.include_router(satellite_router)

app.include_router(assistant_router)
app.include_router(account_router)

app.mount("/", StaticFiles(directory=ROOT / "web" / "dashboard", html=True), name="dashboard")
