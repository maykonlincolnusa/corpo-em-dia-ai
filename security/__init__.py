from .security import hash_password, verify_password
from .crypto import encrypt_text, decrypt_text

# Backwards compatibility: some modules expect `hash_text` name.
def hash_text(text: str) -> str:
	return hash_password(text)

__all__ = ["hash_text", "hash_password", "verify_password", "encrypt_text", "decrypt_text"]
