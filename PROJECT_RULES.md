# PROJECT_RULES.md

# 1. Purpose

This document defines the mandatory engineering, architectural, security, and development rules that every AI agent or developer must obey while contributing to the SecureVault project.

These rules exist to guarantee that SecureVault remains a secure, maintainable, academically aligned, and production-quality password management application.

Violation of these rules is considered a project defect and must be corrected.

---

# 2. Project Philosophy

SecureVault must be developed as a real security product.

It must never be treated as:

* A simple classroom assignment.
* A proof-of-concept with incomplete functionality.
* A demonstration application with fake security.

Every feature must be implemented with professional software engineering standards.

---

# 3. Requirements Alignment Rule

Before implementing any feature, the AI agent must verify alignment with:

1. PROJECT_DOCUMENT.md
2. CLAUDE.md
3. SECURITY_REQUIREMENTS.md
4. CRYPTOGRAPHY_SPEC.md
5. ARCHITECTURE_DECISIONS.md

Every implemented feature should be traceable to a documented requirement.

---

# 4. Development Workflow

Every implementation cycle must follow the process below.

## Step 1: Analysis

Understand:

* The problem.
* Existing implementation.
* Dependencies.
* Security impact.
* Performance implications.
* Future maintainability.

---

## Step 2: Design

Define:

* The responsible module.
* Required interfaces.
* Data flow.
* Error conditions.
* Security considerations.

---

## Step 3: Implementation

Write complete, functional code.

The following are prohibited:

* Placeholder implementations.
* Fake cryptography.
* Unused code.
* Dead code.
* Hardcoded credentials.
* Unnecessary dependencies.

---

## Step 4: Testing

Implementation is incomplete without tests.

Required where applicable:

* Unit tests.
* Integration tests.
* Security tests.
* Database tests.
* Performance tests.
* User interface tests.

---

## Step 5: Documentation

Update relevant documents whenever architecture, security behavior, or user functionality changes.

---

# 5. Source Code Standards

All source code must:

* Follow Python 3.11+ best practices.
* Follow PEP 8 style guidelines.
* Use descriptive naming.
* Include type hints.
* Follow SOLID principles.
* Follow clean architecture principles.
* Prefer composition over unnecessary inheritance.

---

# 6. Architecture Rules

## Separation of Concerns

The application must maintain strict boundaries between:

* User interface.
* Application services.
* Authentication.
* Cryptography.
* Vault management.
* Database access.
* Security monitoring.
* Utility functions.

No module should perform responsibilities belonging to another module.

---

## Dependency Direction

Allowed flow:

UI

↓

Services

↓

Security and Business Logic

↓

Database Layer

↓

Storage

Reverse dependencies are prohibited.

Example:

Database modules must not import UI components.

---

# 7. Error Handling Rules

The application must fail safely.

Requirements:

* Validate all external input.
* Handle expected exceptions.
* Avoid exposing sensitive information in error messages.
* Log useful information without leaking secrets.

Forbidden:

* Broad exception swallowing.
* Empty exception blocks.
* Printing passwords or keys during debugging.

---

# 8. Data Handling Rules

Sensitive information includes:

* Master passwords.
* Encryption keys.
* Plaintext credentials.
* Recovery information.
* Security tokens.

Sensitive data must never:

* Be written into logs.
* Be stored unencrypted.
* Be committed into Git.
* Be displayed unnecessarily.

---

# 9. Database Rules

The database must only contain encrypted sensitive information.

Allowed storage:

* Encrypted usernames.
* Encrypted passwords.
* Encrypted notes.
* Metadata.
* Configuration settings.

Plaintext secrets must not be stored.

---

# 10. User Interface Rules

The user interface must prioritize:

* Security.
* Simplicity.
* Accessibility.
* Reliability.

The UI must not directly perform:

* Encryption.
* Database operations.
* Authentication decisions.

It must communicate through dedicated services.

---

# 11. Dependency Management Rules

Before introducing a new dependency, verify:

* It is actively maintained.
* It has a strong reputation.
* It provides real value.
* It does not introduce unnecessary security risks.

Prefer established security libraries.

---

# 12. Version Control Rules

Commits should be:

* Small.
* Logical.
* Descriptive.
* Related to a single objective.

Avoid commits that combine unrelated changes.

---

# 13. Refactoring Rules

Before refactoring:

* Understand existing behavior.
* Preserve public interfaces when possible.
* Maintain backward compatibility.
* Update tests.

Refactoring must improve code quality without reducing security.

---

# 14. Performance Rules

Security must not be sacrificed for speed.

However, implementations should:

* Avoid unnecessary computations.
* Use efficient algorithms.
* Benchmark cryptographic operations.
* Measure memory consumption.

---

# 15. Final Quality Gate

A feature is considered complete only when:

✓ It satisfies the academic requirements.

✓ It follows SecureVault architecture.

✓ It follows security requirements.

✓ It includes testing.

✓ It contains proper documentation.

✓ It introduces no known security weakness.

---

# End of PROJECT_RULES.md

This document is mandatory for every contributor and AI development agent.
