"""
Transaction Service - Signed transactions with verification
"""

from models import Wallet, Transaction
from extensions import db
from utils.security import sign_transaction, verify_signature, deserialize_public_key
from utils.logger import logger


def create_signed_transaction(
        sender_wallet: Wallet,
        receiver_address: str,
        amount: float,
        sender_private_key
) -> Transaction:
    """
    Create and sign a transaction

    Args:
        sender_wallet: Sender's Wallet object
        receiver_address: Receiver's wallet address
        amount: Amount to transfer
        sender_private_key: Sender's decrypted private key (in memory only)

    Returns:
        Signed Transaction object

    Raises:
        ValueError: If validation fails
    """
    # Validate amount
    if amount <= 0:
        raise ValueError("Amount must be positive")

    # Check balance
    if sender_wallet.balance < amount:
        raise ValueError("Insufficient balance")

    # Find receiver wallet
    receiver_wallet = Wallet.query.filter_by(wallet_address=receiver_address).first()

    if not receiver_wallet:
        raise ValueError("Receiver wallet not found")

    # Prevent self-transfer
    if sender_wallet.wallet_address == receiver_address:
        raise ValueError("Cannot transfer to yourself")

    # Create transaction data string
    transaction_data = f"{sender_wallet.wallet_address}:{receiver_address}:{amount}"

    # Sign transaction with private key
    signature = sign_transaction(transaction_data, sender_private_key)

    # Verify signature with public key (double-check)
    public_key = deserialize_public_key(sender_wallet.public_key)

    if not verify_signature(transaction_data, signature, public_key):
        raise ValueError("Transaction signature verification failed")

    # Update balances
    sender_wallet.balance -= amount
    receiver_wallet.balance += amount

    # Create transaction record
    transaction = Transaction(
        sender_address=sender_wallet.wallet_address,
        receiver_address=receiver_address,
        amount=amount,
        signature=signature
    )

    db.session.add(transaction)
    db.session.commit()

    logger.info(
        f"Transaction created: {sender_wallet.wallet_address[:10]}... -> "
        f"{receiver_address[:10]}..., amount={amount}, signed"
    )

    return transaction


def verify_transaction(transaction: Transaction) -> bool:
    """
    Verify transaction signature

    Args:
        transaction: Transaction object

    Returns:
        True if signature is valid, False otherwise
    """
    # Find sender wallet to get public key
    sender_wallet = Wallet.query.filter_by(
        wallet_address=transaction.sender_address
    ).first()

    if not sender_wallet:
        return False

    # Reconstruct transaction data
    transaction_data = (
        f"{transaction.sender_address}:"
        f"{transaction.receiver_address}:"
        f"{transaction.amount}"
    )

    # Verify signature
    public_key = deserialize_public_key(sender_wallet.public_key)

    return verify_signature(transaction_data, transaction.signature, public_key)