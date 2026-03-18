import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import create_app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def _override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    application = create_app()
    application.dependency_overrides[get_db] = _override_get_db
    return TestClient(application)


PROTOCOL_PAYLOAD = {
    "name": "Standard PCR Transfer",
    "description": "Transfer samples from source to target plate",
    "supported_plate_formats": ["96"],
    "liquid_classes": ["aqueous"],
    "step_definitions": [
        {
            "step_number": 1,
            "source_well": "A01",
            "target_well": "A01",
            "volume_ul": 50.0,
        }
    ],
}


def test_create_protocol(client):
    resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Standard PCR Transfer"
    assert data["version"] == 1
    assert data["approval_state"] == "draft"


def test_list_protocols(client):
    client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    resp = client.get("/api/protocols/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_protocol_by_id(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    resp = client.get(f"/api/protocols/{pid}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Standard PCR Transfer"


def test_update_protocol_increments_version(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    updated = {**PROTOCOL_PAYLOAD, "name": "Updated PCR Transfer"}
    resp = client.put(f"/api/protocols/{pid}", json=updated)
    assert resp.status_code == 200
    assert resp.json()["version"] == 2
    assert resp.json()["name"] == "Updated PCR Transfer"


def test_update_same_content_no_version_bump(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    # Update with identical content
    resp = client.put(f"/api/protocols/{pid}", json=PROTOCOL_PAYLOAD)
    assert resp.status_code == 200
    assert resp.json()["version"] == 1  # no bump


def test_delete_protocol(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    resp = client.delete(f"/api/protocols/{pid}")
    assert resp.status_code == 204
    resp = client.get(f"/api/protocols/{pid}")
    assert resp.status_code == 404


# --- Approval workflow ---


def test_approval_draft_to_pending(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "pending_review"},
    )
    assert resp.status_code == 200
    assert resp.json()["approval_state"] == "pending_review"


def test_approval_pending_to_approved(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "pending_review"},
    )
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "approved"},
    )
    assert resp.status_code == 200
    assert resp.json()["approval_state"] == "approved"


def test_approval_pending_to_rejected(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "pending_review"},
    )
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "rejected"},
    )
    assert resp.status_code == 200
    assert resp.json()["approval_state"] == "rejected"


def test_approval_rejected_back_to_draft(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "pending_review"},
    )
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "rejected"},
    )
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "draft"},
    )
    assert resp.status_code == 200
    assert resp.json()["approval_state"] == "draft"


def test_approval_invalid_transition_returns_400(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    # Draft → Approved directly is not allowed
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "approved"},
    )
    assert resp.status_code == 400
    assert "Cannot transition" in resp.json()["detail"]


def test_approval_archived_blocks_further_transitions(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "archived"},
    )
    resp = client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "draft"},
    )
    assert resp.status_code == 400


def test_update_approved_protocol_resets_to_draft(client):
    create_resp = client.post("/api/protocols/", json=PROTOCOL_PAYLOAD)
    pid = create_resp.json()["id"]
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "pending_review"},
    )
    client.post(
        f"/api/protocols/{pid}/approval",
        json={"approval_state": "approved"},
    )
    # Updating approved protocol with content changes resets to draft
    updated = {**PROTOCOL_PAYLOAD, "name": "Modified After Approval"}
    resp = client.put(f"/api/protocols/{pid}", json=updated)
    assert resp.status_code == 200
    assert resp.json()["approval_state"] == "draft"
    assert resp.json()["version"] == 2
