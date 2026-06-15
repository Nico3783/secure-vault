# SecureVault — Draw.io Diagrams

All architecture and workflow diagrams for the SecureVault project report (Chapters 3 & 4).

## How to Open

**Option 1 — Browser (recommended):**
Open https://app.diagrams.net and drag any `.drawio` file into the page.

**Option 2 — VS Code:**
Install the [Draw.io Integration](https://marketplace.visualstudio.com/items?itemName=hediet.vscode-drawio) extension, then open `.drawio` files directly.

---

## Diagrams

| File | Description | Report Section |
|------|-------------|----------------|
| `system_architecture.drawio` | 4-layer system architecture: UI → Application Services → Security & Cryptography → Database. Shows all components, services, repositories, and external libraries. | Chapter 3 §3.3 |
| `cryptographic_architecture.drawio` | Cryptographic data flow: Master Password → Argon2id → DEK → XChaCha20-Poly1305 → Ciphertext → vault.db. Shows CSPRNG nonce generation, salt management, and security properties. | Chapter 3 §3.4 |
| `data_flow_diagram.drawio` | Data Flow Diagram (DFD): How data moves through the system during authentication, encryption, decryption, password generation, and health audit. Includes data stores and process labels. | Chapter 3 §3.3 |
| `database_erd.drawio` | Database Entity-Relationship Diagram: master_password, categories, credentials, and app_settings tables with columns, data types, and foreign key relationships. | Chapter 3 §3.6 |
| `user_workflow.drawio` | User Workflow swimlane diagram: Login → unlock → add credential → encrypt → copy password → decrypt → paste. Shows interaction between User, Application, Database, and Cryptography layers. | Chapter 3 §3.5 |
| `deployment_diagram.drawio` | Deployment diagram: Python runtime, UI/Services/Crypto/DB layers, external libraries, file system paths, and in-memory security boundary (DEK never written to disk). | Chapter 3 §3.7 |

---

## Exporting to PNG/SVG

To embed in Word/Google Docs:

1. Open the `.drawio` file in https://app.diagrams.net
2. File → Export as → PNG (or SVG)
3. Set zoom to 200% for high resolution
4. Check "Selection Only" if you want to crop
5. Save to `docs/diagrams/png/` folder

Alternatively, use the CLI:
```bash
# Requires draw.io desktop or Docker
docker run --rm -v "$(pwd):/diagrams" jgraph/drawio-export \
  --format png --scale 2 /diagrams/system_architecture.drawio
```

---

## Diagram Descriptions

### 1. System Architecture
The system follows a strict **4-layer architecture**:
- **UI Layer** (PyQt6): Windows, dialogs, widgets — presentation only
- **Application Services**: Business logic (MasterPasswordService, CredentialService, SessionService, SettingsService, etc.)
- **Security & Cryptography**: XChaCha20-Poly1305, Argon2id, CSPRNG — never exposed outside this layer
- **Database Layer**: SQLite with schema management and repositories

### 2. Cryptographic Architecture
Shows the **zero-knowledge data protection model**:
1. User enters master password → Argon2id derives DEK (m=64MB, t=3, p=2)
2. DEK exists only in memory, never written to disk
3. Each credential gets a unique nonce (24 bytes, CSPRNG)
4. XChaCha20-Poly1305 encrypts password + notes with authenticated encryption
5. Ciphertext + nonce stored in SQLite; plaintext immediately cleared

### 3. Data Flow Diagram
Processes: Authentication, Encrypt, Decrypt, Generate Password, Health Audit
Data stores: vault.db (credentials), settings.json (app settings)
External entity: User

### 4. Database ERD
Four tables with relationships:
- `master_password`: Single row storing Argon2id hash, salt, and parameters
- `categories`: User-defined grouping with icon and color
- `credentials`: Core encrypted data — password_encrypted, notes_encrypted, tags (JSON)
- `app_settings`: Key-value configuration store (JSON blob)
- FK: `credentials.category_id → categories.id`

### 5. User Workflow
Swimlane diagram showing the complete user journey from first launch to daily password usage, with each operation mapped to its cryptographic and database operations.

### 6. Deployment Diagram
Shows the runtime environment, component boundaries, library dependencies, file system paths, and the critical security property that DEK exists only in memory.
