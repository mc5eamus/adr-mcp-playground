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


DEVICE_PAYLOAD = {
    "name": "Sim-1",
    "model": "SimDispenser v2",
    "firmware_version": "1.0.0",
    "supported_plate_formats": ["96", "384"],
    "min_volume_ul": 0.5,
    "max_volume_ul": 500.0,
}


def test_register_device(client):
    resp = client.post("/api/devices/", json=DEVICE_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Sim-1"
    assert data["status"] == "offline"
    assert data["supported_plate_formats"] == ["96", "384"]
    assert data["id"] is not None


def test_list_devices(client):
    client.post("/api/devices/", json=DEVICE_PAYLOAD)
    resp = client.get("/api/devices/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_device_by_id(client):
    create_resp = client.post("/api/devices/", json=DEVICE_PAYLOAD)
    device_id = create_resp.json()["id"]
    resp = client.get(f"/api/devices/{device_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Sim-1"


def test_update_device(client):
    create_resp = client.post("/api/devices/", json=DEVICE_PAYLOAD)
    device_id = create_resp.json()["id"]
    updated = {
        **DEVICE_PAYLOAD,
        "name": "Sim-1-Updated",
        "status": "idle",
        "connectivity_state": "connected",
    }
    resp = client.put(f"/api/devices/{device_id}", json=updated)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Sim-1-Updated"
    assert resp.json()["status"] == "idle"


def test_get_nonexistent_device_returns_404(client):
    resp = client.get("/api/devices/9999")
    assert resp.status_code == 404
