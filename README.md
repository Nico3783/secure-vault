# SecureVault

A secure desktop password manager implementing zero-knowledge architecture with advanced cryptographic techniques.

## Overview

SecureVault is a cybersecurity final-year project developed at the Federal University of Technology Akure (FUTA). It demonstrates modern cryptographic practices, secure software architecture, and professional software engineering.

## Features

- **Zero-Knowledge Architecture** — plaintext secrets never leave the client
- **Argon2id Key Derivation** — memory-hard KDF resistant to GPU/ASIC attacks
- **XChaCha20-Poly1305 Encryption** — primary authenticated encryption with 24-byte nonces
- **AES-256-GCM Support** — secondary encryption option
- **Encrypted SQLite Vault** — all sensitive fields encrypted at rest
- **Secure Password Generator** — customizable policy, cryptographically random
- **Password Health Audit** — weak/reused/duplicate detection via zxcvbn
- **Secure Clipboard** — auto-clearing after configurable timeout
- **Auto-Lock** — inactivity-based vault locking
- **Encrypted Backup & Restore** — with integrity validation

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.11+ |
| Desktop UI | PyQt6 |
| Database | SQLite |
| Key Derivation | Argon2id |
| Primary Encryption | XChaCha20-Poly1305 |
| Secondary Encryption | AES-256-GCM |
| Password Analysis | zxcvbn |
| Testing | pytest |
| Linting | ruff, mypy, bandit |

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd securevault

# Create virtual environment (Python 3.11+)
python3 -m venv .venv
source .venv/bin/activate

# Install in development mode
pip install -e ".[dev]"
```

## Usage

```bash
# Run the application (from project root)
PYTHONPATH=src python -m securevault.main

# Or via entry point (after pip install -e .)
securevault
```

## Development

```bash
# Activate virtual environment
source .venv/bin/activate

# Run tests
python -m pytest tests/ -v

# Run tests with coverage
python -m pytest tests/ --cov=src/securevault --cov-report=html

# Run crypto benchmarks
python benchmarks/crypto_benchmark.py

# Lint and format
ruff check src/ tests/
ruff format src/ tests/

# Security scanning
bandit -r src/securevault/
```

## Project Structure

```
securevault/
├── src/securevault/
│   ├── core/              # Application lifecycle, DI container
│   ├── auth/              # Master password, session management
│   ├── crypto/            # Argon2id, XChaCha20, AES-GCM, keys
│   ├── database/          # SQLite connection, schema, migrations
│   ├── vault/             # Credential CRUD, import/export, backup
│   ├── tools/             # Password generator, strength checker, health audit
│   ├── security/          # Clipboard, memory, monitoring, audit
│   ├── services/          # Configuration, settings, notifications
│   ├── config/            # Settings dataclasses
│   ├── monitoring/        # Health monitoring, crash reporter
│   ├── ui/                # PyQt6 windows, widgets, dialogs
│   └── utils/             # Helpers, validators, datetime
├── tests/
│   ├── unit/              # Unit tests (crypto, tools, vault)
│   ├── security/          # Security property tests
│   ├── integration/       # Integration tests (TBD)
│   └── performance/       # Performance tests (TBD)
├── benchmarks/            # Crypto performance benchmarks
├── docs/                  # Documentation
└── reports/               # Generated benchmark/test reports
```

## Security

- Master passwords are never stored
- Encryption keys are derived, not stored
- All crypto operations use authenticated encryption
- Secure memory wiping for sensitive data
- Audit logging for security events

## License

MIT

## Academic Context

Final-Year Project — Cyber Security Department
Federal University of Technology Akure (FUTA)
Supervisor: Dr. O.K. Akinyokun
