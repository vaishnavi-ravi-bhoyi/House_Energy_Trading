from pathlib import Path
from cryptography.hazmat.primitives import serialization
from backend.app.crypto import generate_rsa_private_key

def main():
    folder = Path("backend/keys")
    folder.mkdir(parents=True, exist_ok=True)
    key = generate_rsa_private_key()
    (folder / "private_key.pem").write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    (folder / "public_key.pem").write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    try: (folder / "private_key.pem").chmod(0o600)
    except OSError: pass
    print("RSA keypair created under backend/keys. Keep private_key.pem secret.")

if __name__ == "__main__": main()
