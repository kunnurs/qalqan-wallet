"""
Security utilities - Password hashing, RSA keys, Transaction signing
"""

from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
import hashlib
import base64


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return generate_password_hash(password, method='pbkdf2:sha256')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash"""
    return check_password_hash(password_hash, password)


def generate_rsa_keypair():
    """
    Generate RSA private/public key pair

    Returns:
        (private_key, public_key) tuple
    """
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    public_key = private_key.public_key()

    return private_key, public_key


def serialize_private_key(private_key) -> str:
    """
    Convert private key to PEM string

    Args:
        private_key: RSA private key

    Returns:
        PEM-encoded string
    """
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    return pem.decode("utf-8")


def serialize_public_key(public_key) -> str:
    """
    Convert public key to PEM string

    Args:
        public_key: RSA public key

    Returns:
        PEM-encoded string
    """
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return pem.decode("utf-8")


def deserialize_private_key(pem_string: str):
    """Load private key from PEM string"""
    return serialization.load_pem_private_key(
        pem_string.encode(),
        password=None,
        backend=default_backend()
    )


def deserialize_public_key(pem_string: str):
    """Load public key from PEM string"""
    return serialization.load_pem_public_key(
        pem_string.encode(),
        backend=default_backend()
    )


def generate_wallet_address(public_key) -> str:
    """
    Generate wallet address from public key
    Uses SHA-256 hash of public key

    Args:
        public_key: RSA public key

    Returns:
        Wallet address (0x prefixed hex)
    """
    pem = serialize_public_key(public_key)

    # Hash the public key
    hash_obj = hashlib.sha256(pem.encode())
    address_hash = hash_obj.hexdigest()

    # Format as 0x... address
    return "0x" + address_hash[:40]


def sign_transaction(transaction_data: str, private_key) -> str:
    """
    Sign transaction data with private key

    Args:
        transaction_data: Data to sign (string)
        private_key: RSA private key

    Returns:
        Base64-encoded signature
    """
    signature = private_key.sign(
        transaction_data.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return base64.b64encode(signature).decode()


def verify_signature(transaction_data: str, signature: str, public_key) -> bool:
    """
    Verify transaction signature

    Args:
        transaction_data: Original data
        signature: Base64-encoded signature
        public_key: RSA public key

    Returns:
        True if valid, False otherwise
    """
    try:
        signature_bytes = base64.b64decode(signature)

        public_key.verify(
            signature_bytes,
            transaction_data.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except Exception:
        return False