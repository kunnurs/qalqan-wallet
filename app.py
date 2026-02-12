from flask import Flask, render_template, redirect, url_for, request, jsonify, session
from config import Config
from extensions import db
from models import User
from routes.auth import auth_bp
from routes.wallet import wallet_bp
from routes.analytics import analytics_bp
from utils.security import verify_password
from utils.logger import logger
import os
from datetime import timedelta


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = 'qalqan_secure_session_key_99'

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        PERMANENT_SESSION_LIFETIME=timedelta(hours=2)
    )

    db.init_app(app)

    with app.app_context():
        db.create_all()
        logger.info("Database tables created successfully")

    app.register_blueprint(auth_bp)
    app.register_blueprint(wallet_bp)
    app.register_blueprint(analytics_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/verify_transfer', methods=['POST'])
    def verify_transfer():
        user_login = session.get('login')
        if not user_login:
            return jsonify({'success': False, 'step': 2, 'message': 'SESSION_EXPIRED'}), 401

        data = request.json
        recipient = data.get('receiver_address', '').strip()
        password = data.get('password', '').strip()

        if not recipient.startswith('0x') or len(recipient) < 30:
            return jsonify({'success': False, 'step': 1, 'message': 'INVALID_ADDRESS_FORMAT'}), 400

        user = User.query.filter_by(login=user_login).first()

        if not user or not verify_password(password, user.password_hash):
            return jsonify({'success': False, 'step': 2, 'message': 'INVALID_PASSWORD'}), 403

        return jsonify({'success': True})

    @app.errorhandler(404)
    def not_found(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def server_error(error):
        logger.error(f"Server error: {str(error)}")
        return render_template('500.html'), 500

    return app


if __name__ == '__main__':
    os.makedirs('logs', exist_ok=True)
    app = create_app()
    logger.info("=" * 50)
    logger.info("🚀 Starting Qalqan Wallet Application")
    logger.info("=" * 50)
    print("\n" + "=" * 50)
    print("🚀 QALQAN WALLET - CRYPTO WALLET SYSTEM")
    print("=" * 50)
    print("📍 URL: http://localhost:5000")
    print("📊 Database: PostgreSQL Connected")
    print("🔐 Security: RSA Encryption Active")
    print("🤖 ML Module: Anomaly Detection Ready")
    print("=" * 50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)