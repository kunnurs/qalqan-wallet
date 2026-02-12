"""
Export Service - File I/O Operations
Export transactions to CSV and JSON formats
"""

import csv
import json
from datetime import datetime
from models import Transaction, User
from utils.logger import logger
import os


def export_transactions_to_csv(login, filepath=None):
    """
    Export user's transactions to CSV file

    Args:
        login: User's login
        filepath: Optional custom filepath

    Returns:
        filepath if successful, None otherwise
    """
    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        logger.error(f"Export failed: user {login} not found")
        return None

    address = user.wallet.wallet_address

    transactions = Transaction.query.filter(
        (Transaction.sender_address == address) |
        (Transaction.receiver_address == address)
    ).all()

    if not transactions:
        logger.warning(f"No transactions to export for user {login}")
        return None

    # Generate filepath
    if not filepath:
        os.makedirs('exports', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = f'exports/{login}_transactions_{timestamp}.csv'

    # Write CSV
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)

        # Header
        writer.writerow([
            'ID', 'Sender', 'Receiver', 'Amount',
            'Timestamp', 'Suspicious', 'Anomaly Score', 'Signature'
        ])

        # Data
        for tx in transactions:
            writer.writerow([
                tx.id,
                tx.sender_address[:20] + '...',
                tx.receiver_address[:20] + '...',
                tx.amount,
                tx.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'Yes' if tx.is_suspicious else 'No',
                f'{tx.anomaly_score:.3f}' if tx.anomaly_score else 'N/A',
                tx.signature[:20] + '...'
            ])

    logger.info(f"Exported {len(transactions)} transactions to {filepath}")
    return filepath


def export_transactions_to_json(login, filepath=None):
    """
    Export user's transactions to JSON file

    Args:
        login: User's login
        filepath: Optional custom filepath

    Returns:
        filepath if successful, None otherwise
    """
    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        logger.error(f"Export failed: user {login} not found")
        return None

    address = user.wallet.wallet_address

    transactions = Transaction.query.filter(
        (Transaction.sender_address == address) |
        (Transaction.receiver_address == address)
    ).all()

    if not transactions:
        logger.warning(f"No transactions to export for user {login}")
        return None

    # Generate filepath
    if not filepath:
        os.makedirs('exports', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = f'exports/{login}_transactions_{timestamp}.json'

    # Prepare data
    data = {
        'login': login,
        'wallet_address': address,
        'export_date': datetime.now().isoformat(),
        'total_transactions': len(transactions),
        'transactions': []
    }

    for tx in transactions:
        data['transactions'].append({
            'id': tx.id,
            'sender_address': tx.sender_address,
            'receiver_address': tx.receiver_address,
            'amount': tx.amount,
            'timestamp': tx.timestamp.isoformat(),
            'is_suspicious': tx.is_suspicious,
            'anomaly_score': tx.anomaly_score,
            'signature': tx.signature
        })

    # Write JSON
    with open(filepath, 'w', encoding='utf-8') as jsonfile:
        json.dump(data, jsonfile, indent=2, ensure_ascii=False)

    logger.info(f"Exported {len(transactions)} transactions to {filepath}")
    return filepath