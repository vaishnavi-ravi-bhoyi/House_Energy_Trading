import os
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from .crypto import generate_rsa_private_key

def load_or_create_keypair():
    private_path = Path(os.getenv("PRIVATE_KEY_PATH", "backend/keys/private_key.pem"))
    public_path = Path(os.getenv("PUBLIC_KEY_PATH", "backend/keys/public_key.pem"))
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    if private_path.exists():
        private = serialization.load_pem_private_key(private_path.read_bytes(), password=None)
    else:
        private = generate_rsa_private_key()
        private_path.write_bytes(private.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        try: os.chmod(private_path, 0o600)
        except OSError: pass
    public = private.public_key()
    if not public_path.exists():
        public_path.write_bytes(public.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    return private, public
