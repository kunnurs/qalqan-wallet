#  Qalqan Wallet

> **Secure Cryptocurrency Wallet System with ML-Based Fraud Detection**
> 
> **Final Project by Kunnur Soltanbay**

A full-stack web application implementing a digital wallet system with **RSA cryptographic security**, **transaction signing**, and **machine learning anomaly detection**. Built with Flask using **Service-Oriented Architecture (SOA)** and **strict separation of concerns**.

---

##  System Architecture

The project follows a **layered Service-Oriented Architecture** with clear separation between presentation, business logic, and data layers.

### Architecture Pattern
```
┌─────────────────────────────────────────┐
│   Presentation Layer (Routes)          │  ← Flask Blueprints
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│   Service Layer (Business Logic)       │  ← Core operations
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│   Domain Layer (Models)                 │  ← SQLAlchemy ORM
└─────────────────┬───────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│   Infrastructure (Database + Logging)   │  ← PostgreSQL + Audit logs
└─────────────────────────────────────────┘
```

---

##  Layer Breakdown

### 1️⃣ Presentation Layer (Flask Blueprints)

**Routes interact ONLY with the Service Layer** — no direct database access.

| Blueprint | Responsibility |
|-----------|---------------|
| `auth.py` | User authentication, registration, and seed phrase recovery |
| `wallet.py` | Balance inquiries, fund transfers, dashboard |
| `analytics.py` | Transaction history, ML analytics, data export |

**Key principle:** Routes are thin controllers that delegate all business logic to services.

---

### 2️⃣ Service Layer (Business Logic)

**The core "brain" of the application** where all complex operations reside.

| Service | Purpose |
|---------|---------|
| `user_service.py` | User registration and management |
| `wallet_service.py` | Wallet creation, RSA key generation, encryption |
| `transaction_service.py` | **Atomic transfers** with balance validation and signature verification |
| `ml_service.py` | Isolation Forest anomaly detection |
| `analytics_service.py` | Transaction statistics and pattern analysis |
| `export_service.py` | CSV/JSON export generation |

**Why Service Layer?**
- Routes never touch the database directly
- Business logic is reusable and testable
- Easy to maintain and extend

---

### 3️⃣ Utility & Cryptography Layer

Low-level modules providing **cryptographic operations** and **system utilities**.

| Module | Function |
|--------|----------|
| `encryption.py` | RSA-2048 key pair generation, password-based encryption (Fernet) |
| `security.py` | PBKDF2-SHA256 password hashing, transaction signing/verification |
| `seed_phrase.py` | 12-word BIP-39 compatible mnemonic generation |
| `logger.py` | Centralized audit logging to `/logs/app.log` |
| `errors.py` | Custom exception handling |

---

## 📂 Full Directory Structure
```
FinalProject/
├── app.py                      # Application factory + initialization
├── config.py                   # PostgreSQL connection & security config
├── extensions.py               # SQLAlchemy initialization
├── models.py                   # Database schemas (User, Wallet, Transaction)
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
│
├── routes/                     # 🌐 Presentation Layer (Flask Blueprints)
│   ├── auth.py                 # Authentication & registration
│   ├── wallet.py               # Transfers & balance operations
│   └── analytics.py            # Transaction history & ML analytics
│
├── services/                   # ⚙️ Service Layer (Business Logic)
│   ├── user_service.py         # User management
│   ├── wallet_service.py       # Wallet operations & key encryption
│   ├── transaction_service.py  # Atomic transfer engine
│   ├── ml_service.py           # Anomaly detection (Isolation Forest)
│   ├── analytics_service.py    # Transaction statistics
│   └── export_service.py       # Data export (CSV/JSON)
│
├── utils/                      # 🔒 Cryptography & Utilities
│   ├── encryption.py           # RSA key generation & Fernet encryption
│   ├── security.py             # Password hashing & signature verification
│   ├── seed_phrase.py          # 12-word seed phrase generation
│   ├── logger.py               # Audit logging
│   └── errors.py               # Exception handling
│
├── templates/                  # 🎨 UI Templates (Jinja2)
│   ├── base.html               # Base template with navigation
│   ├── index.html              # Landing page
│   ├── login.html              # Login form
│   ├── register.html           # Registration form
│   ├── seed_phrase.html        # Seed phrase display (shown once)
│   ├── dashboard.html          # User dashboard
│   ├── transfer.html           # Transfer form
│   ├── transactions.html       # Transaction history
│   ├── analytics.html          # Analytics dashboard
│   ├── 404.html                # Not found error
│   └── 500.html                # Server error
│
├── static/                     # 💅 Stylesheets
│   └── style.css               # Professional fintech UI
│
├── logs/                       # 📋 Audit Logs
│   └── app.log                 # All system events logged here
│
├── exports/                    # 📊 Generated Exports
│   └── [user]_transactions_[timestamp].csv/json
│
└── .venv/                      # 🐍 Virtual Environment
```

---

##  Security Architecture

### 1. RSA-2048 Asymmetric Cryptography
- Each wallet has a **unique RSA key pair** (2048-bit)
- **Public key** → used for wallet address generation
- **Private key** → encrypted with user password BEFORE database storage
- **Transaction signing** → private key signs transaction data
- **Signature verification** → public key verifies authenticity

### 2. Password-Based Encryption (PBE)
- User password is **never stored in plaintext**
- Passwords hashed with **PBKDF2-SHA256** (100,000 iterations)
- Private keys encrypted using **Fernet** (AES-128 in CBC mode)
- Encryption key derived from user password using **PBKDF2 with salt**

### 3. Seed Phrase Recovery
- **12-word mnemonic** generated at registration (BIP-39 compatible)
- Encrypted with user password before storage
- **Shown only once** during registration
- User must save it offline for account recovery

### 4. Transaction Integrity
- Every transaction is **cryptographically signed**
- Signature verified before committing to database
- **Atomic operations** ensure balance consistency
- No unsigned transactions allowed

### 5. Audit Logging
- **Every action logged** to `/logs/app.log`
- Logged events:
  - User registration
  - Login attempts (success/failure)
  - Transfers (amount, sender, receiver)
  - ML analysis runs
  - Errors and exceptions
- Rotating file handler (1MB max, 3 backups)

---

##  Technical Setup

### Prerequisites

- **Python 3.8+**
- **PostgreSQL 12+**
- **pip** (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-username/qalqan-wallet.git
cd qalqan-wallet
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure database**

Edit `config.py`:
```python
SQLALCHEMY_DATABASE_URI = "postgresql://username:password@localhost:5432/qalqan_wallet"
SECRET_KEY = "your-secret-key-here"
```

5. **Initialize database**
```bash
python
>>> from app import create_app
>>> from extensions import db
>>> app = create_app()
>>> with app.app_context():
...     db.create_all()
>>> exit()
```

6. **Run application**
```bash
python app.py
```

7. **Access in browser**
```
http://localhost:5000
```

---

##  Transaction Verification Pipeline

Every outgoing transaction passes through a **5-stage verification pipeline**:
```
1. Input Validation
   ├─ Receiver address exists?
   ├─ Amount > 0?
   └─ Not sending to self?
         ↓
2. Balance Integrity Check
   ├─ Sufficient balance?
   └─ Account not locked?
         ↓
3. Private Key Decryption
   ├─ Decrypt with user password
   └─ Keep in memory only (never stored)
         ↓
4. Cryptographic Signing
   ├─ Sign transaction data with private key
   ├─ Verify signature with public key
   └─ Reject if verification fails
         ↓
5. Ledger Commit
   ├─ Update sender balance (-amount)
   ├─ Update receiver balance (+amount)
   ├─ Save transaction record with signature
   └─ Log to audit trail
```

---

##  Machine Learning Implementation

### Algorithm
**Isolation Forest** (scikit-learn) - unsupervised anomaly detection

### Features Analyzed
1. **Transaction Amount** - statistical outliers flagged
2. **Hour of Day** - unusual timing patterns (e.g., 3 AM transfers)
3. **Day of Week** - weekend vs. weekday behavior

### Training
- Model trains on **all historical transactions** in database
- Minimum 5 transactions required for analysis
- Dynamically retrains when new data added

### Detection Output
- **Anomaly Score** (float) - lower = more suspicious
- **is_suspicious** (boolean) - binary classification
- Results stored in `Transaction` model

### Threshold
- Top 10% of outliers flagged as suspicious (contamination=0.1)

---

##  Analytics Features

The analytics system provides:

### Statistics
- Total transactions count
- Total amount sent
- Total amount received
- Average transaction amount
- Suspicious transaction count

### ML-Generated Insights
- Spending pattern analysis
- Activity level assessment
- Net balance trend (spender vs. accumulator)
- Recent activity summary
- Anomaly warnings

### Data Export
- **CSV format** - compatible with Excel/Google Sheets
- **JSON format** - for programmatic access
- Includes all transaction details and signatures
- Stored in `/exports` directory

---

##  Key Features

 **Service-Oriented Architecture** - strict separation of concerns  
 **Flask Blueprints** - modular route organization  
 **RSA-2048 Encryption** - cryptographic wallet security  
 **Password-Based Key Encryption** - private keys encrypted at rest  
 **Transaction Signing** - every transfer cryptographically signed  
 **Signature Verification** - authenticity guaranteed  
 **Machine Learning** - Isolation Forest anomaly detection  
 **12-Word Seed Phrase** - BIP-39 account recovery  
 **Audit Logging** - complete event trail  
 **Data Export** - CSV/JSON transaction reports  

---

##  Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend Framework** | Flask (Python 3.8+) |
| **Architecture** | Service-Oriented Architecture (SOA) |
| **Routing** | Flask Blueprints |
| **Database** | PostgreSQL 12+ |
| **ORM** | SQLAlchemy |
| **Password Hashing** | PBKDF2-SHA256 (100k iterations) |
| **Encryption** | Fernet (AES-128), RSA-2048 |
| **Machine Learning** | scikit-learn (Isolation Forest) |
| **Logging** | Python logging with rotating file handler |
| **Frontend** | Jinja2, HTML5, CSS3 |
| **Seed Phrases** | BIP-39 compatible wordlist |

---

##  Database Schema

### User
- `id` (Primary Key)
- `login` (Unique)
- `password_hash` (PBKDF2-SHA256)
- `created_at` (Timestamp)

### Wallet
- `id` (Primary Key)
- `user_id` (Foreign Key → User)
- `wallet_address` (Unique, SHA-256 hash of public key)
- `public_key` (PEM format)
- `encrypted_private_key` (Fernet encrypted)
- `encrypted_seed` (Fernet encrypted)
- `balance` (Float)

### Transaction
- `id` (Primary Key)
- `sender_address` (String)
- `receiver_address` (String)
- `amount` (Float)
- `signature` (Base64 encoded RSA signature)
- `timestamp` (DateTime)
- `is_suspicious` (Boolean, ML flag)
- `anomaly_score` (Float, ML score)

---

##  Security Best Practices

1. **Never share your 12-word seed phrase**
2. **Use strong passwords** (minimum 8 characters)
3. **Private keys never leave the server** (decrypted in memory only)
4. **Always verify transaction signatures** before sending
5. **Review ML-flagged suspicious transactions**
6. **Regularly backup your seed phrase offline**

---

##  Author

**Kunnur Soltanbay**

**Project:** Qalqan Wallet - Final Project  
**Year:** 2026  
**Institution:** [Astana IT University \ 2-course]

---

##  License

This project is developed for educational purposes as a final project.

---

##  Acknowledgments

- Flask framework and documentation
- SQLAlchemy ORM
- scikit-learn machine learning library
- Cryptography library maintainers
- PostgreSQL development team
- BIP-39 mnemonic specification

---

**Built with  for secure cryptocurrency transactions**