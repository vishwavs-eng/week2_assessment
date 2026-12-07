import hmac, hashlib, os
from fastapi.testclient import TestClient
from main import app, SessionLocal, Customer, Base, engine

os.environ["API_KEY"] = "test-api-key-123"
client = TestClient(app)
KEY = {"X-API-Key": "test-api-key-123"}
WRONG = {"X-API-Key": "wrong-key"}

# Clean test table
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

def test_1_create_success():
    r = client.post("/customers", json={"name":"Arun","email":"arun@test.com","city":"Chennai"}, headers=KEY)
    assert r.status_code == 201
    assert r.json()["email"] == "arun@test.com"

def test_2_missing_key_401():
    r = client.get("/customers")
    assert r.status_code == 401

def test_3_wrong_key_403():
    r = client.get("/customers", headers=WRONG)
    assert r.status_code == 403

def test_4_get_404():
    r = client.get("/customers/99999", headers=KEY)
    assert r.status_code == 404

def test_5_duplicate_409():
    r = client.post("/customers", json={"name":"Arun2","email":"arun@test.com","city":"Chennai"}, headers=KEY)
    assert r.status_code == 409

def test_6_validation_422():
    r = client.post("/customers", json={"name":"X","email":"not-an-email"}, headers=KEY)
    assert r.status_code == 422

def test_7_webhook_valid():
    body = b'{"order_id":1}'
    sig = hmac.new(b"webhook-secret-123", body, hashlib.sha256).hexdigest()
    r = client.post("/webhooks/order-events", content=body, headers={"X-Signature": sig})
    assert r.status_code == 200

def test_8_webhook_tampered_401():
    r = client.post("/webhooks/order-events", content=b'{"order_id":1}', headers={"X-Signature": "bad"})
    assert r.status_code == 401

def test_9_pagination():
    r = client.get("/customers?page=1&per_page=5", headers=KEY)
    assert r.status_code == 200
    assert "data" in r.json()