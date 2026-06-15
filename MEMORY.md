# MEMORY.md

# 1. Purpose

This document serves as the persistent project memory for AI development agents.

It records important decisions, assumptions, completed work, current status, and future considerations.

Every AI agent must read this file before starting a development session and update it after significant work is completed.

---

# 2. Project Overview

Project Name:

SecureVault

Category:

Cybersecurity Desktop Password Manager

Primary Goal:

Develop a secure password manager that demonstrates modern cryptographic techniques, secure software architecture, and professional cybersecurity practices.

---

# 3. Core Security Vision

SecureVault is designed around the following principles:

* Zero-knowledge architecture.
* Strong encryption.
* Secure key management.
* Minimal attack surface.
* Defense in depth.
* Secure defaults.

Security always takes priority over convenience.

---

# 4. Primary Cryptographic Technologies

Approved cryptographic stack:

Key Derivation:

* Argon2id

Primary Encryption:

* XChaCha20-Poly1305

Secondary Encryption Option:

* AES-256-GCM

Randomness Source:

* Python `secrets` module or equivalent cryptographically secure random generator.

---

# 5. Approved Technology Stack

Programming Language:

Python 3.11+

Desktop Framework:

PyQt6

Database:

SQLite

Testing:

pytest

Password Analysis:

zxcvbn

---

# 6. Architectural Memory

The system follows a modular layered architecture.

Major modules:

* Core application layer.
* Authentication module.
* Cryptographic engine.
* Vault management.
* Password tools.
* Database layer.
* Security monitoring.
* User interface.

Business logic must remain independent of the GUI.

---

# 7. Development Memory Log

## Initial State

The repository structure has been designed.

The project governance documents have been created.

The system has not yet entered full implementation.

---

## Completed Decisions

Current approved decisions:

* Python is the implementation language.
* PyQt6 is the desktop interface framework.
* SQLite is the local storage engine.
* Argon2id is the primary key derivation algorithm.
* XChaCha20-Poly1305 is the preferred encryption algorithm.
* AES-256-GCM is available as an additional supported algorithm.
* The application follows a zero-knowledge design.

---

# 8. Current Development Priority

Before implementing any source code, the following documents must be completed:

* SECURITY_REQUIREMENTS.md
* CRYPTOGRAPHY_SPEC.md
* ARCHITECTURE_DECISIONS.md
* RESEARCH_REFERENCE.md
* BACKLOG.md

Only after governance documents are completed should implementation begin.

---

# 9. AI Agent Session Procedure

At the beginning of every session:

1. Read CLAUDE.md.
2. Read MEMORY.md.
3. Review project status.
4. Review pending tasks in BACKLOG.md.
5. Continue work without violating previous decisions.

---

# 10. Decision History

This section must be updated whenever a major decision is made.

Format:

Date:
Decision:
Reason:
Impact:

Example:

Date:
2026-06-12

Decision:
Selected XChaCha20-Poly1305 as the primary encryption algorithm.

Reason:
Provides authenticated encryption with a larger nonce size and strong security properties.

Impact:
All vault encryption services will be designed around this algorithm.

---

# 11. Lessons and Improvements

AI agents should record:

* Security improvements.
* Architectural improvements.
* Performance discoveries.
* Problems encountered.
* Solutions implemented.

This prevents repeated mistakes.

---

# 12. Final Memory Rule

This document is a living record.

It must always represent the current state of SecureVault.

Whenever a significant change occurs, this file must be updated.

---

# End of MEMORY.md
