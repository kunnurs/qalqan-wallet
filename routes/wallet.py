"""
Wallet Routes - Dashboard & Signed Transfers
"""

from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from models import User, Wallet
from services.transaction_service import create_signed_transaction
from services.wallet_service import get_decrypted_private_key
from utils.logger import logger

wallet_bp = Blueprint("wallet", __name__)


@wallet_bp.route("/dashboard/<login>")
def dashboard(login):
    """User dashboard - view wallet balance and address"""
    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        logger.warning(f"Dashboard access failed: user not found ({login})")
        flash("User not found", "error")
        return redirect(url_for('auth.login'))

    logger.info(f"Dashboard accessed: {login}")

    return render_template(
        "dashboard.html",
        login=user.login,
        balance=user.wallet.balance,
        wallet_address=user.wallet.wallet_address
    )


@wallet_bp.route("/transfer/<login>", methods=["GET", "POST"])
def transfer(login):
    """Transfer funds with transaction signing"""

    # Verify sender exists
    sender_user = User.query.filter_by(login=login).first()

    if not sender_user or not sender_user.wallet:
        flash("Sender not found", "error")
        return redirect(url_for('auth.login'))

    if request.method == "POST":
        receiver_address = request.form.get("receiver_address")
        amount_str = request.form.get("amount")
        password = request.form.get("password")  # Need password to decrypt private key

        # Validation
        if not receiver_address or not amount_str or not password:
            flash("All fields are required", "error")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )

        # Validate amount
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            flash("Invalid amount", "error")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )

        # Check receiver exists
        receiver_wallet = Wallet.query.filter_by(wallet_address=receiver_address).first()

        if not receiver_wallet:
            flash("Receiver wallet address not found", "error")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )

        # Check not sending to self
        if sender_user.wallet.wallet_address == receiver_address:
            flash("Cannot transfer to yourself", "error")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )

        # Decrypt private key (in memory only!)
        try:
            private_key = get_decrypted_private_key(sender_user.wallet, password)
        except ValueError as e:
            flash("Invalid password - cannot decrypt private key", "error")
            logger.warning(f"Transfer failed: invalid password for {login}")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )

        # Create signed transaction
        try:
            tx = create_signed_transaction(
                sender_wallet=sender_user.wallet,
                receiver_address=receiver_address,
                amount=amount,
                sender_private_key=private_key  # Private key never stored!
            )

            flash(f"Successfully transferred {amount} QLC! Transaction signed and verified.", "success")
            logger.info(f"Transfer: {login} -> {receiver_address[:10]}..., amount: {amount}")

            return redirect(url_for('wallet.dashboard', login=login))

        except ValueError as e:
            flash(str(e), "error")
            logger.warning(f"Transfer failed: {login}, error: {str(e)}")
            return render_template(
                "transfer.html",
                login=login,
                balance=sender_user.wallet.balance
            )
        finally:
            # Explicitly delete private key from memory
            del private_key

    # GET request
    return render_template(
        "transfer.html",
        login=login,
        balance=sender_user.wallet.balance
    )