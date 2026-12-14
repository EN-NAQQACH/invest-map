import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.routers import auth
from app.services import supabase
from app.services.seed_data import seed_database


@pytest.fixture
def cloud(monkeypatch):
    monkeypatch.setattr(settings, "INVESTMAP_SUPABASE", True)
    monkeypatch.setattr(settings, "SUPABASE_URL", "https://storage.example.test")
    monkeypatch.setattr(settings, "SUPABASE_SERVICE_ROLE_KEY", "server-only")
    monkeypatch.setattr(settings, "SUPABASE_ANON_KEY", "client")
    return TestClient(app)


def test_no_cloud_reset_or_demo_access(cloud):
    with pytest.raises(RuntimeError):
        seed_database(force_reset=True)
    data = {"email": "admin@investmap.ma"}
    assert cloud.post("/api/auth/login", json=data).status_code == 401
    assert cloud.post("/api/auth/switch-demo-user", json=data).status_code == 404
    assert cloud.get("/api/auth/demo-profiles").json() == []


def test_signup_waits_for_confirmation(cloud, monkeypatch):
    def signup(method, url, headers, **kwargs):
        assert url.endswith("/auth/v1/signup")
        assert headers == {"apikey": "client"}
        assert "password" not in kwargs["json"]["data"]
        return httpx.Response(200, json={"id": "unconfirmed"})

    monkeypatch.setattr(httpx, "request", signup)
    data = dict(email="new@example.test", password="example-password", full_name="Test", role="porteur")
    assert cloud.post("/api/auth/register", json=data).json() == {"confirmation_required": True}
    data["role"] = "admin"
    assert cloud.post("/api/auth/register", json=data).status_code == 400


def test_only_supabase_tokens_are_accepted(cloud, monkeypatch):
    def reject(method, url, headers, **kwargs):
        assert headers["apikey"] == "client"
        assert url.endswith("/auth/v1/user")
        return httpx.Response(401)

    monkeypatch.setattr(httpx, "request", reject)
    token = auth.create_access_token({"sub": "usr-admin-001"})
    assert cloud.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_temporary_document_links_are_scoped(cloud, monkeypatch):
    def sign(method, url, headers, **kwargs):
        assert url.endswith("/object/sign/documents/p/v/file.pdf")
        assert headers["apikey"] == "server-only"
        assert kwargs["json"]["expiresIn"] == 120
        return httpx.Response(200, json={"signedURL": "/object/sign/documents/p/v/file.pdf?token=test"})

    monkeypatch.setattr(httpx, "request", sign)
    assert supabase.signed_url("documents/p/v/file.pdf", "documents").endswith("?token=test")
    with pytest.raises(HTTPException):
        supabase.signed_url("documents/../reels/file", "documents")
    with pytest.raises(HTTPException):
        supabase.signed_url("reels/file", "documents")
