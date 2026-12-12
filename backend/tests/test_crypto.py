import base64
import pytest
from cryptography.exceptions import InvalidTag, InvalidSignature
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from backend.app.crypto import generate_rsa_private_key, encrypt_payload, decrypt_payload, sign_response, EncryptedPayload
from backend.app.canonical import canonical_json, sha256_hex, verify_sha256
from backend.app.models import HouseInput

def test_canonical_json_and_sha256():
    a = {k: HouseInput(used=1, generated=2) for k in "ABCD"}
    b = dict(reversed(list(a.items())))
    assert canonical_json(a) == canonical_json(b)
    assert sha256_hex(canonical_json(a)) == sha256_hex(canonical_json(b))
    digest = sha256_hex(canonical_json(a))
    assert verify_sha256(canonical_json(a), digest)
    assert not verify_sha256(canonical_json(b) + b"tamper", digest)

def test_aes_gcm_and_tamper_detection():
    key = generate_rsa_private_key()
    item = encrypt_payload(b"secret", key.public_key())
    assert decrypt_payload(item, key) == b"secret"
    damaged = EncryptedPayload(item.nonce, item.ciphertext[:-1] + bytes([item.ciphertext[-1] ^ 1]), item.wrapped_key)
    with pytest.raises(InvalidTag): decrypt_payload(damaged, key)

def test_rsa_wrap_and_pss_signature():
    key = generate_rsa_private_key()
    item = encrypt_payload(b"data", key.public_key())
    assert decrypt_payload(item, key) == b"data"
    signature = base64.b64decode(sign_response(b"response", key))
    key.public_key().verify(signature, b"response", padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=hashes.SHA256().digest_size), hashes.SHA256())
    with pytest.raises(InvalidSignature):
        key.public_key().verify(signature, b"changed", padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=hashes.SHA256().digest_size), hashes.SHA256())
