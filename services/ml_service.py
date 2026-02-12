"""
Machine Learning Service - Anomaly Detection
Uses Isolation Forest to detect suspicious transactions
"""

from sklearn.ensemble import IsolationForest
import numpy as np
from models import Transaction
from extensions import db
from utils.logger import logger


class AnomalyDetector:
    """
    Isolation Forest-based anomaly detector for transactions
    """

    def __init__(self, contamination=0.1):
        """
        Initialize the anomaly detector

        Args:
            contamination: Expected proportion of outliers (default 10%)
        """
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.is_trained = False
        logger.info("Anomaly detector initialized")

    def prepare_features(self, transactions):
        """
        Extract features from transactions for ML model

        Features:
        - Amount
        - Hour of day
        - Day of week
        """
        if not transactions:
            return np.array([])

        features = []
        for tx in transactions:
            # Feature 1: Transaction amount
            amount = float(tx.amount)

            # Feature 2: Hour of day (0-23)
            hour = tx.timestamp.hour

            # Feature 3: Day of week (0-6)
            day_of_week = tx.timestamp.weekday()

            features.append([amount, hour, day_of_week])

        return np.array(features)

    def train(self, transactions):
        """
        Train the model on historical transactions

        Args:
            transactions: List of Transaction objects
        """
        if len(transactions) < 5:
            logger.warning("Not enough transactions to train ML model (need at least 5)")
            return False

        features = self.prepare_features(transactions)

        if len(features) == 0:
            logger.warning("No valid features extracted for training")
            return False

        self.model.fit(features)
        self.is_trained = True
        logger.info(f"Anomaly detector trained on {len(transactions)} transactions")
        return True

    def detect_anomalies(self, transactions):
        """
        Detect anomalies in transactions

        Args:
            transactions: List of Transaction objects to analyze

        Returns:
            List of (transaction, is_suspicious, anomaly_score)
        """
        if not self.is_trained:
            logger.warning("Model not trained yet, training now...")
            if not self.train(transactions):
                return []

        features = self.prepare_features(transactions)

        if len(features) == 0:
            return []

        # Predict: -1 for anomaly, 1 for normal
        predictions = self.model.predict(features)

        # Get anomaly scores (lower = more anomalous)
        scores = self.model.decision_function(features)

        results = []
        for i, tx in enumerate(transactions):
            is_suspicious = predictions[i] == -1
            anomaly_score = float(scores[i])
            results.append((tx, is_suspicious, anomaly_score))

        return results

    def update_database(self, analysis_results):
        """
        Update transaction records with anomaly detection results

        Args:
            analysis_results: List of (transaction, is_suspicious, anomaly_score)
        """
        updated_count = 0
        suspicious_count = 0

        for tx, is_suspicious, score in analysis_results:
            tx.is_suspicious = is_suspicious
            tx.anomaly_score = score

            if is_suspicious:
                suspicious_count += 1
                logger.warning(f"Suspicious transaction detected: ID={tx.id}, Amount={tx.amount}, Score={score:.3f}")

            updated_count += 1

        db.session.commit()
        logger.info(f"Updated {updated_count} transactions, {suspicious_count} marked as suspicious")

        return updated_count, suspicious_count


# Global detector instance
detector = AnomalyDetector()


def analyze_all_transactions():
    """
    Analyze all transactions in the database

    Returns:
        (updated_count, suspicious_count) tuple
    """
    transactions = Transaction.query.all()

    if len(transactions) < 5:
        logger.info(f"Only {len(transactions)} transactions found, skipping ML analysis (need at least 5)")
        return 0, 0

    # Train model
    detector.train(transactions)

    # Detect anomalies
    results = detector.detect_anomalies(transactions)

    # Update database
    updated, suspicious = detector.update_database(results)

    return updated, suspicious


def analyze_user_transactions(login):
    """
    Analyze transactions for a specific user

    Args:
        login: User login to analyze

    Returns:
        (total_analyzed, suspicious_count) tuple
    """
    from models import User

    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        return 0, 0

    address = user.wallet.wallet_address

    # Get user's transactions
    transactions = Transaction.query.filter(
        (Transaction.sender_address == address) |
        (Transaction.receiver_address == address)
    ).all()

    if len(transactions) < 5:
        logger.info(f"User {login} has only {len(transactions)} transactions, skipping ML analysis")
        return 0, 0

    # Use global detector (train on all data first)
    all_transactions = Transaction.query.all()
    if not detector.is_trained or len(all_transactions) != len(Transaction.query.all()):
        detector.train(all_transactions)

    # Analyze user's transactions
    results = detector.detect_anomalies(transactions)

    # Update database
    updated, suspicious = detector.update_database(results)

    return updated, suspicious