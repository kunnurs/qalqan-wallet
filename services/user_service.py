"""
User Service - Registration with seed phrase generation
"""

from models import User
from extensions import db
from utils.security import hash_password
from utils.logger import logger


def create_user(login: str, password: str) -> User:
    """
    Create new user with hashed password

    Args:
        login: User login
        password: User password

    Returns:
        Created User object

    Raises:
        ValueError: If user already exists
    """
    # Check if user exists
    existing_user = User.query.filter_by(login=login).first()
    if existing_user:
        logger.warning(f"Registration failed: user {login} already exists")
        raise ValueError("User already exists")

    # Create user
    user = User(
        login=login,
        password_hash=hash_password(password)
    )

    db.session.add(user)
    db.session.commit()

    logger.info(f"User created: {login}")

    return user