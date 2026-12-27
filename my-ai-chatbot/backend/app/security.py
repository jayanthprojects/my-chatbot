from cryptography.fernet import Fernet, InvalidToken
from .config import TOKEN_ENCRYPTION_KEY

def _fernet():
    if not TOKEN_ENCRYPTION_KEY:
        raise RuntimeError("Set TOKEN_ENCRYPTION_KEY in backend/.env")
    try:
        return Fernet(TOKEN_ENCRYPTION_KEY.encode())
    except Exception as exc:
        raise RuntimeError("Invalid TOKEN_ENCRYPTION_KEY; generate a Fernet key.") from exc

def encrypt_text(value):
    return _fernet().encrypt(value.encode())

def decrypt_text(value):
    try:
        return _fernet().decrypt(value).decode()
    except InvalidToken as exc:
        raise RuntimeError("Could not decrypt OAuth credentials; check TOKEN_ENCRYPTION_KEY.") from exc
