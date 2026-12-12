import base64
import os
from dataclasses import dataclass
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes, serialization

@dataclass
class EncryptedPayload:
    nonce: bytes
    ciphertext: bytes
    wrapped_key: bytes

def generate_rsa_private_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=3072)

def encrypt_payload(plaintext, public_key):
    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
    wrapped = public_key.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return EncryptedPayload(nonce, ciphertext, wrapped)

def decrypt_payload(encrypted, private_key):
    key = private_key.decrypt(encrypted.wrapped_key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return AESGCM(key).decrypt(encrypted.nonce, encrypted.ciphertext, None)

def sign_response(message, private_key):
    signature = private_key.sign(message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=hashes.SHA256().digest_size), hashes.SHA256())
    return base64.b64encode(signature).decode("ascii")

def public_key_pem(public_key):
    return public_key.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
