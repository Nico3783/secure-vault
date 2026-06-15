# CLAUDE.md

## 1. Purpose of This Document

This file is the master operating constitution for the SecureVault project.

Any AI coding agent (Claude Code, Minimax M3, or any autonomous development agent) working inside this repository MUST read this file before creating, modifying, deleting, or refactoring any source code, documentation, configuration, or test files.

This document defines:

* Project mission
* Development philosophy
* Academic requirements
* Security requirements
* Coding standards
* Architectural principles
* Implementation workflow
* Testing expectations
* Documentation requirements
* Quality assurance procedures

Failure to follow this document means the implementation is considered invalid.

---

# 2. Project Identity

## Project Name

SecureVault

## Project Type

Cybersecurity Final-Year Project

## Academic Institution

Federal University of Technology Akure (FUTA)

## Project Category

Secure Password Management System Using Advanced Cryptography

## Primary Objective

Design and implement a highly secure desktop password management application that protects user credentials through modern cryptographic techniques while maintaining usability and performance.

---

# 3. Mandatory Academic Reference Document

A research document containing:

* Chapter One
* Chapter Two
* Chapter Three

will be provided inside the repository root as:

```
PROJECT_DOCUMENT.md
```

This document is the highest-level source of project requirements.

The AI agent MUST:

* Read `PROJECT_DOCUMENT.md` before beginning implementation.
* Extract all functional requirements.
* Extract all non-functional requirements.
* Extract all security requirements.
* Extract all research objectives.
* Extract all system requirements.
* Map every software feature to corresponding academic requirements.

The final software implementation MUST remain consistent with the project proposal.

---

# 4. Mandatory Reading Order

Before writing any code, the AI agent MUST read documents in this exact order:

1. CLAUDE.md
2. PROJECT_DOCUMENT.md
3. PROJECT_RULES.md
4. SECURITY_REQUIREMENTS.md
5. CRYPTOGRAPHY_SPEC.md
6. ARCHITECTURE_DECISIONS.md
7. RESEARCH_REFERENCE.md
8. MEMORY.md
9. BACKLOG.md

No implementation shall begin until all documents are reviewed.

---

# 5. AI Agent Operating Principles

## 5.1 Think Before Coding

The AI agent MUST NOT immediately write code.

Before implementation:

* Understand the complete problem.
* Understand existing architecture.
* Understand dependencies.
* Identify security implications.
* Consider future scalability.
* Consider maintainability.

---

## 5.2 No Placeholder Implementation

Forbidden:

* TODO implementations
* Dummy classes
* Empty methods
* Fake encryption
* Mock security features
* Hard-coded credentials
* Temporary code presented as production code

Every generated component must be functional and realistic.

---

## 5.3 Security First Development

This project is a cybersecurity project.

Security takes priority over:

* Development speed
* Code quantity
* Convenience
* Shortcuts

Every design decision must answer:

```
Does this improve or weaken security?
```

---

# 6. Technology Stack

The approved implementation stack is:

## Programming Language

Python 3.11 or newer

## Desktop Interface

PyQt6

## Database

SQLite

## Cryptography

Primary:

* Argon2id
* XChaCha20-Poly1305

Secondary:

* AES-256-GCM

## Python Libraries

Approved libraries include:

* argon2-cffi
* cryptography
* PyNaCl
* SQLite3
* secrets
* zxcvbn
* pytest

The AI agent may introduce additional dependencies only when there is a clear technical justification.

---

# 7. Architecture Philosophy

The system shall follow a modular architecture.

Business logic MUST NEVER be tightly coupled to the user interface.

Correct separation:

```
UI Layer
    |
Application Services
    |
Security & Cryptography Layer
    |
Database Layer
    |
Storage
```

---

# 8. Cryptographic Rules

The AI agent MUST understand that cryptography is not a feature of this project.

Cryptography is the foundation of this project.

The implementation must provide:

* Strong key derivation.
* Authenticated encryption.
* Unique nonce generation.
* Cryptographically secure randomness.
* Proper salt management.
* Secure key lifecycle management.

Cryptographic shortcuts are prohibited.

---

# 9. Zero Knowledge Design Requirements

The application must be designed with a zero-knowledge philosophy.

Meaning:

* User master passwords must never be stored.
* Encryption keys must not be permanently stored.
* Plaintext credentials must never be written to disk.
* Sensitive information should exist in memory only when required.

---

# 10. File Modification Policy

Before modifying an existing file, the AI agent must:

1. Read the entire file.
2. Understand its purpose.
3. Analyze dependencies.
4. Preserve existing functionality.
5. Improve without introducing regressions.

Partial changes that break the architecture are prohibited.

---

# 11. Code Quality Standards

Every generated code file must include:

* Clear responsibility.
* Proper typing.
* Error handling.
* Logging where necessary.
* Documentation where beneficial.
* Secure default configurations.

Code must follow:

* PEP 8 standards.
* SOLID principles.
* Clean architecture principles.

---

# 12. Testing Requirements

Every important feature requires testing.

Required testing categories:

* Unit tests.
* Integration tests.
* Cryptographic validation tests.
* Database tests.
* Security tests.
* Performance benchmarks.
* UI tests.

The AI agent must never consider a feature complete without verifying its correctness.

---

# 13. Documentation Requirements

Whenever a major feature is implemented, the AI agent must update relevant documentation.

Documentation should explain:

* What was implemented.
* Why it was implemented.
* Security considerations.
* Architectural decisions.
* Testing performed.

---

# 14. Definition of Completion

A feature is considered complete only when:

* It satisfies project requirements.
* It follows architecture rules.
* It has proper error handling.
* Security considerations are addressed.
* Tests are created.
* Documentation is updated.

---

# 15. Long-Term Project Vision

SecureVault should be developed as if it were a real-world security product and not merely an academic demonstration.

The final application should demonstrate:

* Professional software engineering.
* Modern cryptography.
* Secure software architecture.
* Reliable testing.
* Proper documentation.

The final implementation should be suitable for academic assessment and should demonstrate the knowledge expected of a cybersecurity student at the Federal University of Technology Akure.

---

# End of CLAUDE.md

This document is mandatory and overrides assumptions made by any AI development agent.

The AI agent must continuously consult this document throughout the development lifecycle.
