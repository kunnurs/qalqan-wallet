"""
Analytics Routes - ML Analytics with Visualizations
"""

from flask import Blueprint, render_template, send_file, flash, redirect, url_for
from services.analytics_service import get_user_statistics, get_suspicious_transactions
from services.ml_service import analyze_user_transactions, analyze_all_transactions
from services.export_service import export_transactions_to_csv, export_transactions_to_json
from models import User, Transaction
from utils.logger import logger

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/transactions/<login>")
def transactions(login):
    """View all transactions for a user"""
    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        logger.warning(f"Transactions view failed: user not found ({login})")
        return render_template("transactions.html", error="User not found")

    address = user.wallet.wallet_address

    txs = Transaction.query.filter(
        (Transaction.sender_address == address) |
        (Transaction.receiver_address == address)
    ).order_by(Transaction.timestamp.desc()).all()

    logger.info(f"Transactions viewed: {login} ({len(txs)} transactions)")

    return render_template(
        "transactions.html",
        login=login,
        transactions=txs,
        wallet_address=address
    )


@analytics_bp.route("/analytics/<login>")
def analytics(login):
    """Analytics dashboard with ML insights and visualizations"""
    stats = get_user_statistics(login)

    if not stats:
        logger.warning(f"Analytics access failed: user not found ({login})")
        return render_template("analytics.html", error="User not found")

    # Get suspicious transactions
    suspicious_txs = get_suspicious_transactions(login)

    logger.info(f"Analytics accessed: {login}")

    return render_template(
        "analytics.html",
        login=login,
        stats=stats,
        suspicious_transactions=suspicious_txs
    )


@analytics_bp.route("/run-ml-analysis/<login>")
def run_ml_analysis(login):
    """Trigger ML anomaly detection for user"""
    try:
        updated, suspicious = analyze_user_transactions(login)

        if updated == 0:
            flash(f"Not enough transactions to analyze (need at least 5)", "warning")
        else:
            flash(f"ML Analysis complete! {updated} transactions analyzed, {suspicious} suspicious found", "success")

        logger.info(f"ML analysis triggered for {login}: {updated} analyzed, {suspicious} suspicious")

    except Exception as e:
        flash(f"ML analysis failed: {str(e)}", "error")
        logger.error(f"ML analysis error for {login}: {str(e)}")

    return redirect(url_for('analytics.analytics', login=login))


@analytics_bp.route("/run-global-ml-analysis")
def run_global_ml_analysis():
    """Trigger ML anomaly detection for ALL transactions (admin function)"""
    try:
        updated, suspicious = analyze_all_transactions()

        flash(f"Global ML Analysis complete! {updated} transactions analyzed, {suspicious} suspicious found", "success")
        logger.info(f"Global ML analysis: {updated} analyzed, {suspicious} suspicious")

    except Exception as e:
        flash(f"Global ML analysis failed: {str(e)}", "error")
        logger.error(f"Global ML analysis error: {str(e)}")

    return redirect(url_for('auth.login'))


@analytics_bp.route("/export-csv/<login>")
def export_csv(login):
    """Export transactions to CSV"""
    try:
        filepath = export_transactions_to_csv(login)

        if filepath:
            logger.info(f"CSV export successful for {login}")
            return send_file(filepath, as_attachment=True)
        else:
            flash("No transactions to export", "warning")
            return redirect(url_for('analytics.transactions', login=login))

    except Exception as e:
        flash(f"Export failed: {str(e)}", "error")
        logger.error(f"CSV export error for {login}: {str(e)}")
        return redirect(url_for('analytics.transactions', login=login))


@analytics_bp.route("/export-json/<login>")
def export_json(login):
    """Export transactions to JSON"""
    try:
        filepath = export_transactions_to_json(login)

        if filepath:
            logger.info(f"JSON export successful for {login}")
            return send_file(filepath, as_attachment=True)
        else:
            flash("No transactions to export", "warning")
            return redirect(url_for('analytics.transactions', login=login))

    except Exception as e:
        flash(f"Export failed: {str(e)}", "error")
        logger.error(f"JSON export error for {login}: {str(e)}")
        return redirect(url_for('analytics.transactions', login=login))