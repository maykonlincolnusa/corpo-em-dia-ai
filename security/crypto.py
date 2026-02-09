from cryptography.fernet import Fernet
from config import FERNET_KEY

# Use FERNET_KEY from config (comes from env or generated at startup)
cipher = Fernet(FERNET_KEY.encode())


def encrypt_text(text: str) -> bytes:
    return cipher.encrypt(text.encode())


def decrypt_text(token: bytes) -> str:
    return cipher.decrypt(token).decode()
