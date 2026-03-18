import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import create_app


@pytest.fixture
def app():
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
    return application


@pytest.fixture
def client(app):
    return TestClient(app)


TEMPLATE_PAYLOAD = {
    "name": "Standard 96-well",
    "format_type": "96",
    "row_count": 8,
    "column_count": 12,
    "max_volume_per_well_ul": 200.0,
}


def test_create_plate_template(client):
    resp = client.post("/api/plate-templates/", json=TEMPLATE_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Standard 96-well"
    assert data["id"] is not None


def test_list_plate_templates(client):
    client.post("/api/plate-templates/", json=TEMPLATE_PAYLOAD)
    resp = client.get("/api/plate-templates/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_plate_template_by_id(client):
    create_resp = client.post("/api/plate-templates/", json=TEMPLATE_PAYLOAD)
    template_id = create_resp.json()["id"]
    resp = client.get(f"/api/plate-templates/{template_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Standard 96-well"


def test_update_plate_template(client):
    create_resp = client.post("/api/plate-templates/", json=TEMPLATE_PAYLOAD)
    template_id = create_resp.json()["id"]
    updated = {**TEMPLATE_PAYLOAD, "name": "Updated 96-well"}
    resp = client.put(f"/api/plate-templates/{template_id}", json=updated)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated 96-well"


def test_delete_plate_template(client):
    create_resp = client.post("/api/plate-templates/", json=TEMPLATE_PAYLOAD)
    template_id = create_resp.json()["id"]
    resp = client.delete(f"/api/plate-templates/{template_id}")
    assert resp.status_code == 204
    resp = client.get(f"/api/plate-templates/{template_id}")
    assert resp.status_code == 404


def test_get_nonexistent_template_returns_404(client):
    resp = client.get("/api/plate-templates/9999")
    assert resp.status_code == 404
