import base64
import json
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from backend.app.main import app, public_key

def payload():
    return {"houses": {
        "A": {"used": 10, "generated": 15},
        "B": {"used": 20, "generated": 12},
        "C": {"used": 8, "generated": 18},
        "D": {"used": 15, "generated": 10},
    }}

def test_end_to_end_and_signature():
    with TestClient(app) as client:
        response = client.post("/api/submissions", json=payload())
        assert response.status_code == 200
        data = response.json()
        assert data["totals"]["used"] == 53 and data["totals"]["generated"] == 55
        assert [(t["sender"], t["receiver"], t["energy_kwh"]) for t in data["trading"]["transfers"]] == [
            ("A", "B", 5), ("C", "B", 3), ("C", "D", 5)
        ]
        signature = base64.b64decode(data.pop("signature"))
        message = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        public_key.verify(signature, message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=hashes.SHA256().digest_size), hashes.SHA256())

def test_invalid_and_negative_inputs():
    with TestClient(app) as client:
        assert client.post("/api/submissions", json={"houses": {}}).status_code == 422
        bad = payload(); bad["houses"]["A"]["used"] = -1
        assert client.post("/api/submissions", json=bad).status_code == 422
        bad = payload(); bad["houses"]["A"]["used"] = "abc"
        assert client.post("/api/submissions", json=bad).status_code == 422
