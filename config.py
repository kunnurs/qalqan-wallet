class Config:
    SQLALCHEMY_DATABASE_URI = (
        "postgresql://postgres:kunnurs720062007@localhost:5432/qalqan_wallet"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "qalqan-secret-key"
