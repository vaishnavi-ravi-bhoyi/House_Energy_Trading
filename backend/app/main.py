import json
import logging
import os
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from .models import SubmissionRequest
from .validation import parse_submission
from .canonical import canonical_json, sha256_hex, verify_sha256
from .crypto import encrypt_payload, decrypt_payload, sign_response, public_key_pem, EncryptedPayload
from .key_manager import load_or_create_keypair
from .repository import InMemorySubmissionRepository, StoredSubmission
from .calculations import calculate
from .trading import match_energy

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("energy_api")
repo = InMemorySubmissionRepository()
private_key, public_key = load_or_create_keypair()
app = FastAPI(title="Four-House Energy Exchange API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")], allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

@app.get("/api/health")
def health(): return {"status": "ok"}

@app.get("/api/public-key")
def get_public_key(): return {"public_key_pem": public_key_pem(public_key)}

@app.post("/api/submissions")
def create_submission(payload: dict):
    try:
        request = parse_submission(payload)
    except (ValidationError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=exc.errors() if isinstance(exc, ValidationError) else str(exc))
    canonical = canonical_json(request.houses)
    digest = sha256_hex(canonical)
    submission_id = str(uuid.uuid4())
    try:
        encrypted = encrypt_payload(canonical, public_key)
        repo.save(StoredSubmission(submission_id, encrypted.nonce, encrypted.ciphertext, encrypted.wrapped_key, digest))
        saved = repo.get(submission_id)
        if saved is None: raise RuntimeError("Stored submission could not be retrieved")
        restored = decrypt_payload(EncryptedPayload(saved.nonce, saved.ciphertext, saved.wrapped_key), private_key)
        if not verify_sha256(restored, saved.payload_sha256):
            logger.error("Integrity check failed for submission %s", submission_id)
            raise HTTPException(status_code=500, detail="Payload integrity verification failed")
        validated = SubmissionRequest.model_validate(json.loads(restored))
        houses, totals = calculate(validated.houses)
        trading = match_energy(houses)
        result = {"submission_id": submission_id, "houses": [x.model_dump() for x in houses], "totals": totals.model_dump(), "trading": trading, "payload_sha256": digest}
        # Emit whole-valued measurements as JSON integers so browser JSON.stringify
        # produces the same canonical signed bytes as Python.
        def normalize(value):
            if isinstance(value, dict): return {k: normalize(v) for k, v in value.items()}
            if isinstance(value, list): return [normalize(v) for v in value]
            if isinstance(value, float) and value.is_integer(): return int(value)
            return value
        result = normalize(result)
        signed = json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        result["signature"] = sign_response(signed, private_key)
        logger.info("Processed submission %s; integrity verified", submission_id)
        return result
    except HTTPException: raise
    except Exception as exc:
        logger.exception("Secure submission processing failed")
        raise HTTPException(status_code=500, detail="Secure submission processing failed") from exc
