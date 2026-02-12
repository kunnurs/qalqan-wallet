"""
Encryption utilities for private keys and seed phrases
Uses Fernet (symmetric encryption) with password-derived key
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os


def derive_key_from_password(password: str, salt: bytes = None) -> tuple:
    """
    Derive encryption key from password using PBKDF2

    Args:
        password: User's password
        salt: Salt bytes (generates new if None)

    Returns:
        (key, salt) tuple
    """
    if salt is None:
        salt = os.urandom(16)

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )

    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))

    return key, salt


def encrypt_with_password(data: str, password: str) -> str:
    """
    Encrypt data using password

    Args:
        data: Data to encrypt
        password: Password

    Returns:
        Encrypted data (base64) with salt prepended
    """
    key, salt = derive_key_from_password(password)

    f = Fernet(key)
    encrypted = f.encrypt(data.encode())

    # Prepend salt to encrypted data (salt:encrypted)
    result = base64.b64encode(salt).decode() + ':' + encrypted.decode()

    return result


def decrypt_with_password(encrypted_data: str, password: str) -> str:
    """
    Decrypt data using password

    Args:
        encrypted_data: Encrypted data with salt
        password: Password

    Returns:
        Decrypted data
    """
    try:
        # Split salt and encrypted data
        salt_b64, encrypted = encrypted_data.split(':', 1)
        salt = base64.b64decode(salt_b64)

        # Derive key
        key, _ = derive_key_from_password(password, salt)

        # Decrypt
        f = Fernet(key)
        decrypted = f.decrypt(encrypted.encode())

        return decrypted.decode()

    except Exception as e:
        raise ValueError("Decryption failed - invalid password or corrupted data")