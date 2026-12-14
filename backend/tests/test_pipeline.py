import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.passage import Passage
from app.models.version import ProjectVersion
from app.services.seed_data import seed_database

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    seed_database(force_reset=True)

client = TestClient(app)

def get_auth_token(email: str) -> str:
    res = client.post("/api/auth/switch-demo-user", json={"email": email})
    assert res.status_code == 200
    return res.json()["access_token"]

def test_reprocess_does_not_duplicate_passages():
    token_porteur = get_auth_token("porteur@investmap.ma")
    
    db = SessionLocal()
    try:
        initial_passages_count = db.query(Passage).filter(Passage.project_id == "proj-smartdrop-fes-001").count()
        assert initial_passages_count > 0

        # Relancer le traitement du document
        res = client.post(
            "/api/documents/doc-smartdrop-bp-001/reprocess",
            headers={"Authorization": f"Bearer {token_porteur}"}
        )
        assert res.status_code == 200

        # Vérifier que le nombre de passages n'a pas été doublé
        new_passages_count = db.query(Passage).filter(Passage.project_id == "proj-smartdrop-fes-001").count()
        assert new_passages_count == initial_passages_count
    finally:
        db.close()
