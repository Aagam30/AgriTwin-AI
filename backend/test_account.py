from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from backend import account
from backend.main import app


def sign_in(client, subject):
    response = client.get("/api/account/login")
    state = parse_qs(urlsplit(response.headers["location"]).query)["state"]
    user = dict(sub=subject, email=subject+"@example.org", email_verified=True, name="Farmer")
    with patch.object(account, "identity", return_value=user):
        response = client.get("/api/account/callback", params=dict(code="test", state=state))
    assert response.headers["location"] == "/#account"


def run():
    headers = {"origin": account.origin, "x-agritwin": "dashboard"}
    with TemporaryDirectory() as tmp, patch.object(account, "database_url", None), patch.object(account, "production", False), \
            patch.object(account, "enabled", True), \
            patch.object(account, "path", Path(tmp)/"test.sqlite3"):
        first, second = [TestClient(app, follow_redirects=False, headers=headers) for _ in range(2)]
        base = "/api/account"
        farm = dict(name="North", district="INDORE", crop="Wheat", area=2, lat=22, lon=75)
        assert first.post(base+"/farms", json=farm).status_code == 401
        assert first.get(base+"/callback?state=wrong&code=test").headers["location"].startswith("/?login=failed")
        sign_in(first, "one")
        assert first.put(base+"/profile", json=dict(name="A", village="B")).status_code == 200
        assert first.post(base+"/farms", json={**farm, "lon": None}).status_code == 422
        assert first.post(base+"/farms", json=farm).status_code == 200
        saved = first.get(base).json()["farms"][0]
        sign_in(second, "two")
        assert second.get(base).json()["farms"] == []
        url = base+"/farms/"+str(saved["id"])
        assert second.delete(url).status_code == 404
        assert first.delete(url, headers={"origin":"https://example.org"}).status_code == 403
        assert first.post(base+"/logout").status_code == 200
        assert "profile" not in first.get(base).json()
        sign_in(first, "one")
        data = first.get(base).json()
        assert data["profile"]["name"] == "A" and data["farms"] == [saved]
        assert first.delete(url).status_code == 200
        print("Account checks passed")


if __name__ == "__main__":
    run()
