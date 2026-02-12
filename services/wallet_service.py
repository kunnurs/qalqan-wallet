"""
Wallet Service - Wallet creation with encryption
"""

from models import Wallet
from extensions import db
from utils.security import (
    generate_rsa_keypair,
    serialize_public_key,
    serialize_private_key,
    generate_wallet_address
)
from utils.encryption import encrypt_with_password
from utils.seed_phrase import generate_seed_phrase
from utils.logger import logger

import hashlib


def create_wallet_for_user(user_id: int, password: str) -> tuple:
    private_key, public_key = generate_rsa_keypair()
    wallet_address = generate_wallet_address(public_key)
    seed_phrase = generate_seed_phrase(23)

    private_key_pem = serialize_private_key(private_key)
    public_key_pem = serialize_public_key(public_key)

    encrypted_private_key = encrypt_with_password(private_key_pem, password)
    encrypted_seed = encrypt_with_password(seed_phrase, password)

    seed_hash = hashlib.sha256(seed_phrase.encode()).hexdigest()

    wallet = Wallet(
        user_id=user_id,
        wallet_address=wallet_address,
        public_key=public_key_pem,
        encrypted_private_key=encrypted_private_key,
        encrypted_seed=encrypted_seed,
        seed_hash=seed_hash,
        balance=0.0
    )

    db.session.add(wallet)
    db.session.commit()

    return wallet, seed_phrase


def get_decrypted_private_key(wallet: Wallet, password: str):
    """
    Decrypt and return private key (NEVER store, only use in memory)

    Args:
        wallet: Wallet object
        password: User's password

    Returns:
        Decrypted private key object

    Raises:
        ValueError: If decryption fails
    """
    from utils.encryption import decrypt_with_password
    from utils.security import deserialize_private_key

    try:
        # Decrypt private key PEM
        private_key_pem = decrypt_with_password(
            wallet.encrypted_private_key,
            password
        )

        # Deserialize to key object
        private_key = deserialize_private_key(private_key_pem)

        return private_key

    except Exception as e:
        logger.error(f"Private key decryption failed: {str(e)}")
        raise ValueError("Failed to decrypt private key - invalid password")