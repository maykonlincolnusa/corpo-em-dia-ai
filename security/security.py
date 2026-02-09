import hashlib
import binascii
import secrets


def hash_password(password: str, iterations: int = 100_000) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256.

    Returns a string in format: iterations$salt$hexdigest
    """
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), iterations)
    hashed = binascii.hexlify(dk).decode()
    return f"{iterations}${salt}${hashed}"


def verify_password(password: str, stored: str) -> bool:
    """Verify a password against stored PBKDF2 value."""
    try:
        iterations, salt, hashed = stored.split('$')
        iterations = int(iterations)
        dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), iterations)
        return binascii.hexlify(dk).decode() == hashed
    except Exception:
        return False
