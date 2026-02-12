from models import Transaction, User, Wallet
from sqlalchemy import func
from utils.logger import logger
import pandas as pd
from datetime import datetime, timedelta
from collections import Counter

def get_user_statistics(login):
    user = User.query.filter_by(login=login).first()

    if not user or not user.wallet:
        return None

    address = user.wallet.wallet_address

    transactions = Transaction.query.filter(
        (Transaction.sender_address == address) |
        (Transaction.receiver_address == address)
    ).order_by(Transaction.timestamp.desc()).all()

    total_transactions = len(transactions)

    if total_transactions == 0:
        return {
            "total_transactions": 0,
            "total_sent": 0,
            "total_received": 0,
            "average_amount": 0,
            "suspicious_count": 0,
            "has_data": False
        }

    sent_txs = [tx for tx in transactions if tx.sender_address == address]
    received_txs = [tx for tx in transactions if tx.receiver_address == address]

    total_sent = sum(tx.amount for tx in sent_txs)
    total_received = sum(tx.amount for tx in received_txs)
    average_amount = sum(tx.amount for tx in transactions) / total_transactions
    suspicious_count = sum(1 for tx in transactions if tx.is_suspicious)

    amounts = [tx.amount for tx in transactions]

    if len(amounts) > 0:
        min_amount = min(amounts)
        max_amount = max(amounts)
        bins = []
        labels = []
        bin_size = (max_amount - min_amount) / 10 if max_amount > min_amount else 1

        for i in range(10):
            bin_start = min_amount + (i * bin_size)
            bin_end = min_amount + ((i + 1) * bin_size)
            count = sum(1 for amt in amounts if bin_start <= amt < bin_end)
            bins.append(count)
            labels.append(f"{bin_start:.1f}-{bin_end:.1f}")

        histogram_data = {"labels": labels, "counts": bins}
    else:
        histogram_data = {"labels": [], "counts": []}

    recipient_counter = Counter(tx.receiver_address for tx in sent_txs)
    top_recipients = recipient_counter.most_common(5)
    frequent_recipients = {
        "labels": [addr[:10] + "..." for addr, _ in top_recipients],
        "counts": [count for _, count in top_recipients]
    }

    category_pie = {
        "labels": ["Sent", "Received"],
        "counts": [len(sent_txs), len(received_txs)]
    }

    df = pd.DataFrame({
        'date': [tx.timestamp.date() for tx in transactions],
        'amount': [tx.amount for tx in transactions]
    })

    if not df.empty:
        daily_stats = df.groupby('date').agg({'amount': ['sum', 'count']}).reset_index()
        activity_timeline = {
            "labels": [str(d) for d in daily_stats['date'].tolist()],
            "amounts": [float(x) for x in daily_stats[('amount', 'sum')].tolist()],
            "data_list": [int(x) for x in daily_stats[('amount', 'count')].tolist()]
        }
    else:
        activity_timeline = {"labels": [], "amounts": [], "data_list": []}

    insights = generate_insights(
        transactions=transactions,
        sent_txs=sent_txs,
        received_txs=received_txs,
        total_sent=total_sent,
        total_received=total_received,
        average_amount=average_amount
    )

    logger.info(f"Analytics generated for user: {login}")

    return {
        "total_transactions": total_transactions,
        "total_sent": round(total_sent, 2),
        "total_received": round(total_received, 2),
        "average_amount": round(average_amount, 2),
        "suspicious_count": suspicious_count,
        "has_data": True,
        "histogram": histogram_data,
        "frequent_recipients": frequent_recipients,
        "category_pie": category_pie,
        "activity_timeline": activity_timeline,
        "insights": insights
    }

def generate_insights(transactions, sent_txs, received_txs, total_sent, total_received, average_amount):
    insights = []
    if len(transactions) > 10:
        insights.append(f"You are an active user with {len(transactions)} transactions")
    elif len(transactions) > 5:
        insights.append(f"You have {len(transactions)} transactions - moderate activity")
    else:
        insights.append(f"You have {len(transactions)} transactions - getting started")

    if total_sent > total_received:
        insights.append(f"Net spending: -{total_sent - total_received:.2f} QLC")
    elif total_received > total_sent:
        insights.append(f"Net income: +{total_received - total_sent:.2f} QLC")

    if average_amount > 100:
        insights.append(f"Large transactions: average {average_amount:.2f} QLC")
    else:
        insights.append(f"Standard transactions: average {average_amount:.2f} QLC")

    if transactions:
        last_tx_time = transactions[0].timestamp
        diff = datetime.utcnow() - last_tx_time
        hours = diff.total_seconds() / 3600
        if hours < 24:
            insights.append("Active today")
        else:
            insights.append(f"Last transaction {int(hours/24)} day(s) ago")

    suspicious_count = sum(1 for tx in transactions if tx.is_suspicious)
    insights.append(f"⚠️ {suspicious_count} suspicious detected" if suspicious_count > 0 else "✓ Security: OK")
    return insights

def get_suspicious_transactions(login):
    user = User.query.filter_by(login=login).first()
    if not user or not user.wallet:
        return []
    address = user.wallet.wallet_address
    return Transaction.query.filter(
        ((Transaction.sender_address == address) | (Transaction.receiver_address == address)) &
        (Transaction.is_suspicious == True)
    ).all()