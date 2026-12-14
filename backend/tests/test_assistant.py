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

def test_authorized_investor_gets_amount_citation():
    token = get_auth_token("investisseur@investmap.ma")
    res = client.post(
        "/api/assistant/ask",
        json={
            "project_id": "proj-smartdrop-fes-001",
            "question": "Quel montant SmartDrop recherche-t-il ?"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert "800 000" in data["answer"]
    assert data["is_found_in_dossier"] is True
    assert len(data["citations"]) > 0
    # Vérification stricte du numéro de page (page 3)
    assert data["citations"][0]["page_number"] == 3
    assert "business_plan_smartdrop.pdf" in data["citations"][0]["document_name"]

def test_assistant_declares_missing_information_when_absent():
    token = get_auth_token("investisseur@investmap.ma")
    res = client.post(
        "/api/assistant/ask",
        json={
            "project_id": "proj-smartdrop-fes-001",
            "question": "Quels sont les brevets déposés par SmartDrop en Asie et au Japon ?"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["is_found_in_dossier"] is False
    assert "absente" in data["answer"].lower()
    assert len(data["citations"]) == 0

def test_unvalidated_investor_is_rejected():
    token = get_auth_token("investisseur_pending@investmap.ma")
    res = client.post(
        "/api/assistant/ask",
        json={
            "project_id": "proj-smartdrop-fes-001",
            "question": "Quel est le montant recherché ?"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403
    assert "profil investisseur doit être validé" in res.json()["detail"].lower()
