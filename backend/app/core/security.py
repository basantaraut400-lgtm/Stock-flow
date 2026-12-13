
from hashlib import sha256
from secrets import token_urlsafe

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password using the recommended Argon2 configuration."""
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its stored hash."""
    return password_hasher.verify(password, password_hash)


def generate_session_token() -> str:
    """Generate a cryptographically secure session token."""
    return token_urlsafe(32)


def hash_token(token: str) -> str:
    """Hash a session token before storing it in the database."""
    return sha256(token.encode("utf-8")).hexdigest()
