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

def test_prevent_duplicate_active_contact_requests():
    token_investor = get_auth_token("investisseur@investmap.ma")
    
    # Une demande démo existe déjà en attente pour SmartDrop
    res = client.post(
        "/api/contact-requests",
        json={
            "project_id": "proj-smartdrop-fes-001",
            "message": "Deuxième tentative de demande"
        },
        headers={"Authorization": f"Bearer {token_investor}"}
    )
    assert res.status_code == 400
    assert "déjà en attente" in res.json()["detail"].lower()

def test_porteur_receives_and_accepts_contact_request():
    token_porteur = get_auth_token("porteur@investmap.ma")
    
    # Liste des demandes reçues
    res_my = client.get("/api/contact-requests/my", headers={"Authorization": f"Bearer {token_porteur}"})
    assert res_my.status_code == 200
    requests = res_my.json()
    assert len(requests) >= 1
    req = requests[0]
    assert req["status"] == "pending"

    # Répondre positivement
    res_respond = client.post(
        f"/api/contact-requests/{req['id']}/respond",
        json={"status": "accepted", "response_message": "Avec grand plaisir pour échanger dès jeudi !"},
        headers={"Authorization": f"Bearer {token_porteur}"}
    )
    assert res_respond.status_code == 200
    assert res_respond.json()["status"] == "accepted"
