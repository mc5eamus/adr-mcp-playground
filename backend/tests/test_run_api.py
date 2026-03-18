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


@pytest.fixture
def protocol_id(client):
    """Create a protocol and return its ID."""
    resp = client.post(
        "/api/protocols/",
        json={
            "name": "Test Protocol",
            "description": "for run tests",
            "supported_plate_formats": ["96"],
            "step_definitions": [
                {"source_well": "A01", "target_well": "B01", "volume_ul": 50}
            ],
        },
    )
    return resp.json()["id"]


@pytest.fixture
def device_id(client):
    """Create a device and return its ID."""
    resp = client.post(
        "/api/devices/",
        json={"name": "Sim-Run", "supported_plate_formats": ["96"]},
    )
    return resp.json()["id"]


def test_create_run(client, protocol_id):
    resp = client.post(
        "/api/runs/",
        json={"protocol_id": protocol_id, "operator": "lab_user"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["protocol_id"] == protocol_id
    assert data["operator"] == "lab_user"
    assert data["status"] == "idle"
    assert data["created_at"] is not None


def test_list_runs(client, protocol_id):
    client.post("/api/runs/", json={"protocol_id": protocol_id})
    resp = client.get("/api/runs/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_run_by_id(client, protocol_id):
    create_resp = client.post("/api/runs/", json={"protocol_id": protocol_id})
    run_id = create_resp.json()["id"]
    resp = client.get(f"/api/runs/{run_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == run_id


def test_assign_device(client, protocol_id, device_id):
    create_resp = client.post("/api/runs/", json={"protocol_id": protocol_id})
    run_id = create_resp.json()["id"]

    resp = client.put(
        f"/api/runs/{run_id}/device",
        json={"device_id": device_id},
    )
    assert resp.status_code == 200
    assert resp.json()["assigned_device_id"] == device_id


def test_assign_plates(client, protocol_id):
    create_resp = client.post("/api/runs/", json={"protocol_id": protocol_id})
    run_id = create_resp.json()["id"]

    plates = [
        {"plate_id": 1, "role": "source", "template_id": 1},
        {"plate_id": 2, "role": "target", "template_id": 1},
    ]
    mapping = {"1": "position_1", "2": "position_2"}

    resp = client.put(
        f"/api/runs/{run_id}/plates",
        json={"plate_assignments": plates, "position_mapping": mapping},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["plate_assignments"]) == 2
    assert data["position_mapping"]["1"] == "position_1"


def test_get_nonexistent_run_returns_404(client):
    resp = client.get("/api/runs/9999")
    assert resp.status_code == 404
