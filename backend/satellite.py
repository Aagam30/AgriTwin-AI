from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from functools import lru_cache
import numpy as np
import requests
import ctypes
from pathlib import Path

# Vercel's Python runtime lacks the system Expat library required by GDAL.
expat = Path(__file__).with_name("libexpat.so.1")
if expat.is_file():
    ctypes.CDLL(str(expat))

import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
from rasterio.enums import Resampling
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()
SIZE = 40

def read_band(item, key, lon, lat):
    asset = item["assets"][key]
    url = asset["href"]
    if not url.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/"):
        raise ValueError("Unexpected imagery host")
    with rasterio.open(url) as source:
        x, y = transform("EPSG:4326", source.crs, [lon], [lat])
        left = round((x[0] - 200 - source.transform.c) / 20) * 20 // int(source.res[0])
        top = round((source.transform.f - y[0] - 200) / 20) * 20 // int(source.res[1])
        width = round(400 / source.res[0])
        if left < 0 or top < 0 or left + width > source.width or top + width > source.height:
            raise ValueError("Outside tile")
        pixels = source.read(1, window=Window(left, top, width, width),
                             out_shape=(SIZE, SIZE), resampling=Resampling.nearest)
    if key == "scl":
        return pixels
    band = asset["raster:bands"][0]
    return np.where(pixels == band["nodata"], np.nan,
                    pixels * band["scale"] + band["offset"])

def scene(item, lon, lat):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="15",
                      GDAL_HTTP_MAX_RETRY="1"):
        with ThreadPoolExecutor(3) as pool:
            red, nir, scl = pool.map(lambda key: read_band(item,key,lon,lat), ["red","nir","scl"])
    valid = np.isin(scl, [4,5]) & (red >= 0) & (nir >= 0) & (nir + red > 0)
    values = np.divide(nir-red, nir+red, out=np.full(red.shape,np.nan), where=valid)
    if not valid.any():
        raise ValueError("No clear land pixels")
    return {"scene":item["id"],"date":item["properties"]["datetime"][:10],
            "mean_ndvi":round(float(np.nanmean(values)),3),
            "coverage_pct":round(float(valid.mean()*100),1),
            "pixels":np.where(valid,values.round(3),None).tolist(),
            "resolution_m":10,"width_m":400,"lat":lat,"lon":lon,
            "source":"Copernicus Sentinel-2 L2A / Earth Search"}

@lru_cache(maxsize=64)
def lookup(lon, lat, end):
    start = end - timedelta(days=30)
    response = requests.get("https://earth-search.aws.element84.com/v1/search",params={
        "collections":"sentinel-2-l2a","bbox":f"{lon},{lat},{lon+0.001},{lat+0.001}",
        "datetime":f"{start}T00:00:00Z/{end}T23:59:59Z","limit":30},timeout=18)
    response.raise_for_status()
    items = sorted(response.json()["features"], key=lambda a:a["properties"].get("eo:cloud_cover",100))
    if not items:
        raise HTTPException(404,"No scene in this period")
    for item in items[:3]:
        try:
            return scene(item,lon,lat)
        except (ValueError, rasterio.errors.RasterioError, KeyError):
            continue
    raise HTTPException(503,"No usable land pixels or imagery unavailable")

@router.get("/api/ndvi")
def ndvi(lat:float=Query(ge=20,le=27),lon:float=Query(ge=74,le=83),end:date|None=None):
    end=end or date.today()
    if end < date(2018,1,1) or end > date.today():
        raise HTTPException(422,"Choose a date from 2018 to today")
    try:
        return lookup(round(lon,5),round(lat,5),end)
    except requests.RequestException as exc:
        raise HTTPException(503,"Satellite catalogue unavailable") from exc
