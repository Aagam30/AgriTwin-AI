import hashlib
import os
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.parse import urlencode

import requests
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field

router = APIRouter(prefix="/api/account")
origin = os.getenv("AGRITWIN_ORIGIN", "http://127.0.0.1:8014").rstrip("/")
redirect = origin + "/api/account/callback"
client_id = os.getenv("GOOGLE_CLIENT_ID")
secret = os.getenv("GOOGLE_CLIENT_SECRET")
enabled = bool(client_id and secret)
path = Path(os.getenv("AGRITWIN_DB", "private/farmers.sqlite3"))
week = 604800


@contextmanager
def storage():
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS farmers (
            subject TEXT PRIMARY KEY, email TEXT, name TEXT, village TEXT DEFAULT '')""")
        db.execute("""CREATE TABLE IF NOT EXISTS sessions (
            digest TEXT PRIMARY KEY, owner TEXT, expires INTEGER)""")
        db.execute("""CREATE TABLE IF NOT EXISTS farms (
            id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT, name TEXT, district TEXT,
            crop TEXT, area REAL, lat REAL, lon REAL)""")
        yield db


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def cookie(response, key, value, age):
    response.set_cookie(key, value, max_age=age, httponly=True, samesite="lax",
                        secure=origin.startswith("https://"), path="/api/account")


@router.get("/login")
def login():
    if not enabled:
        raise HTTPException(503)
    state = secrets.token_urlsafe(32)
    params = dict(client_id=client_id, redirect_uri=redirect, response_type="code",
                  scope="openid email profile", state=state, prompt="select_account")
    response = RedirectResponse("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params))
    cookie(response, "state", state, 600)
    return response


def identity(code):
    token = requests.post("https://oauth2.googleapis.com/token", timeout=12, data={
        "code": code, "client_id": client_id, "client_secret": secret,
        "redirect_uri": redirect, "grant_type": "authorization_code"})
    token.raise_for_status()
    user = requests.get("https://openidconnect.googleapis.com/v1/userinfo", timeout=12,
                        headers={"Authorization": "Bearer " + token.json()["access_token"]})
    user.raise_for_status()
    return user.json()


@router.get("/callback")
def callback(request: Request, state: str = "", code: str = ""):
    response = RedirectResponse("/?login=failed#account", status_code=303)
    cookie(response, "state", "", 0)
    if not enabled or not code or not state or not secrets.compare_digest(
            state.encode(), request.cookies.get("state", "").encode()):
        return response
    try:
        user = identity(code)
        subject, email = user["sub"], user["email"]
        if not subject or not email or user.get("email_verified") is not True:
            return response
    except (requests.RequestException, KeyError, ValueError, TypeError):
        return response
    session = secrets.token_urlsafe(32)
    with storage() as db:
        db.execute("""INSERT INTO farmers(subject,email,name) VALUES (?,?,?)
            ON CONFLICT(subject) DO UPDATE SET email=excluded.email""",
            (subject, email, (user.get("name") or email)[:100]))
        db.execute("DELETE FROM sessions WHERE expires<=? OR digest=?",
                   (time.time(), digest(request.cookies.get("session", ""))))
        db.execute("INSERT INTO sessions VALUES (?,?,?)", (digest(session), subject, time.time()+week))
    response.headers["location"] = "/#account"
    cookie(response, "session", session, week)
    return response


def owner(request, db):
    if request.method != "GET" and (request.headers.get("origin") != origin or
                                     request.headers.get("x-agritwin") != "dashboard"):
        raise HTTPException(403)
    row = db.execute("SELECT owner FROM sessions WHERE digest=? AND expires>?",
                     (digest(request.cookies.get("session", "")), time.time())).fetchone()
    if not row:
        raise HTTPException(401)
    return row["owner"]


@router.get("")
def account(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    if not request.cookies.get("session"):
        return {"enabled": enabled}
    with storage() as db:
        try:
            subject = owner(request, db)
        except HTTPException:
            return {"enabled": enabled}
        profile = db.execute("SELECT name,email,village FROM farmers WHERE subject=?", (subject,)).fetchone()
        farms = db.execute("""SELECT id,name,district,crop,area,lat,lon FROM farms
                           WHERE owner=? ORDER BY id DESC""", (subject,)).fetchall()
        return {"enabled": enabled, "profile": dict(profile), "farms": [dict(farm) for farm in farms]}


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    village: str = Field(max_length=100)


class Farm(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    district: str
    crop: str
    area: float = Field(gt=0, le=100000)
    lat: float | None = Field(None, ge=20, le=27)
    lon: float | None = Field(None, ge=74, le=83)


@router.put("/profile")
def profile(request: Request, data: Profile):
    with storage() as db:
        db.execute("UPDATE farmers SET name=?,village=? WHERE subject=?",
                   (data.name, data.village, owner(request, db)))


@router.post("/farms")
def save_farm(request: Request, farm: Farm):
    from backend.main import districts
    with storage() as db:
        subject = owner(request, db)
        if (farm.crop not in ("Wheat", "Soyabean") or farm.district not in districts()
                or (farm.lat is None) != (farm.lon is None)):
            raise HTTPException(422)
        db.execute("""INSERT INTO farms(owner,name,district,crop,area,lat,lon)
                    VALUES (?,?,?,?,?,?,?)""",
                   (subject, farm.name, farm.district, farm.crop, farm.area, farm.lat, farm.lon))


@router.delete("/farms/{farm_id}")
def remove_farm(request: Request, farm_id: int):
    with storage() as db:
        if not db.execute("DELETE FROM farms WHERE id=? AND owner=?",
                          (farm_id, owner(request, db))).rowcount:
            raise HTTPException(404)


@router.post("/logout")
def logout(request: Request, response: Response):
    with storage() as db:
        owner(request, db)
        db.execute("DELETE FROM sessions WHERE digest=?", (digest(request.cookies["session"]),))
    cookie(response, "session", "", 0)
