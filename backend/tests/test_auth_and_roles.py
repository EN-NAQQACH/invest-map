import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.seed_data import seed_database

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    seed_database(force_reset=True)

client = TestClient(app)

def get_auth_token(email: str) -> str:
    res = client.post("/api/auth/switch-demo-user", json={"email": email})
    assert res.status_code == 200
    return res.json()["access_token"]

def test_login_demo_profiles():
    for email in ["porteur@investmap.ma", "investisseur@investmap.ma", "admin@investmap.ma"]:
        res = client.post("/api/auth/login", json={"email": email})
        assert res.status_code == 200
        assert "access_token" in res.json()
        assert res.json()["user"]["email"] == email

def test_rbac_porteur_cannot_access_admin_pending_projects():
    token = get_auth_token("porteur@investmap.ma")
    res = client.get("/api/admin/pending-projects", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403

def test_rbac_investor_cannot_review_projects():
    token = get_auth_token("investisseur@investmap.ma")
    res = client.post(
        "/api/admin/projects/proj-smartdrop-fes-001/review",
        json={"decision": "approve"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403

def test_admin_has_full_review_access():
    token = get_auth_token("admin@investmap.ma")
    res = client.get("/api/admin/pending-projects", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

def test_investor_registration():
    res = client.post(
        "/api/auth/register",
        json={
            "email": "nouveau_investisseur@investmap.ma",
            "password": "SecretPassword123!",
            "full_name": "Tariq Mansouri",
            "role": "investisseur",
            "is_mre": True,
            "country_residence": "Belgique",
            "organization": "Brussels Diaspora Fund"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == "nouveau_investisseur@investmap.ma"
    assert data["user"]["role"] == "investisseur"
    assert data["user"]["is_mre"] is True

def test_porteur_registration_with_first_project():
    res = client.post(
        "/api/auth/register",
        json={
            "email": "nouveau_porteur@investmap.ma",
            "password": "SecretPassword123!",
            "full_name": "Fatima Zahra",
            "role": "porteur",
            "project_title": "Sahara Olive Tech",
            "project_region": "Drâa-Tafilalet",
            "project_sector": "AgriTech"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["role"] == "porteur"
