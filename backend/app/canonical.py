import hashlib
import hmac
import json
from .models import HOUSES

def canonical_json(houses):
    data = {"houses": {name: {"generated": float(houses[name].generated), "used": float(houses[name].used)} for name in HOUSES}}
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()

def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()

def verify_sha256(data, expected_digest):
    return hmac.compare_digest(sha256_hex(data), expected_digest)
