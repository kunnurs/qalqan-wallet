from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from models import User
from services.user_service import create_user
from services.wallet_service import create_wallet_for_user
from utils.security import verify_password
from utils.logger import logger
from extensions import db
import hashlib
from utils.security import hash_password, generate_rsa_keypair, serialize_private_key, serialize_public_key, generate_wallet_address
from utils.encryption import encrypt_with_password

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not login or not password or not confirm_password:
            return render_template("register.html", error="All fields are required")

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match")

        if len(password) < 8:
            return render_template("register.html", error="Password must be at least 8 characters")

        try:
            user = create_user(login, password)
            wallet, seed_phrase = create_wallet_for_user(user.id, password)
            return render_template("seed_phrase.html", login=login, seed_phrase=seed_phrase, wallet_address=wallet.wallet_address)
        except Exception as e:
            return render_template("register.html", error=str(e))
    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password")
        if not login or not password:
            return render_template("login.html", error="Login and password are required")
        user = User.query.filter_by(login=login).first()
        if not user or not verify_password(password, user.password_hash):
            return render_template("login.html", error="Invalid credentials")

        session.permanent = True
        session['login'] = login
        session['user_id'] = user.id
        return redirect(url_for("wallet.dashboard", login=login))
    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))

@auth_bp.route("/recover", methods=["GET", "POST"])
def recover():
    if request.method == "POST":
        login = request.form.get("login")
        seed_input = request.form.get("seed_phrase").strip().lower()
        new_password = request.form.get("new_password")
        user = User.query.filter_by(login=login).first()
        if not user or not user.wallet:
            return render_template("recover.html", error="User not found")
        input_hash = hashlib.sha256(seed_input.encode()).hexdigest()
        if input_hash == user.wallet.seed_hash:
            user.password_hash = hash_password(new_password)
            user.wallet.encrypted_seed = encrypt_with_password(seed_input, new_password)
            new_priv, new_pub = generate_rsa_keypair()
            user.wallet.public_key = serialize_public_key(new_pub)
            user.wallet.encrypted_private_key = encrypt_with_password(serialize_private_key(new_priv), new_password)
            user.wallet.wallet_address = generate_wallet_address(new_pub)
            db.session.commit()
            return redirect(url_for("auth.login"))
    return render_template("recover.html")