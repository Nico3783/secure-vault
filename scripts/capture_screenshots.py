"""Capture screenshots of all SecureVault UI windows for documentation.

Run with:
    QT_QPA_PLATFORM=offscreen PYTHONPATH=src .venv/bin/python scripts/capture_screenshots.py

Screenshots are saved to docs/screenshots/.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Must be set before any Qt imports
os.environ["QT_QPA_PLATFORM"] = "offscreen"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# Create QApplication before importing any UI modules
app = QApplication([])

from securevault.core.dependency_container import DependencyContainer
from securevault.core.event_bus import EventBus
from securevault.core.startup import StartupManager
from securevault.constants import APP_NAME

SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def init_services() -> DependencyContainer:
    """Initialize all services (same as SecureVaultApp startup)."""
    event_bus = EventBus()
    container = DependencyContainer(event_bus=event_bus)
    startup = StartupManager(container=container)
    startup.run()
    return container


def capture_login(container: DependencyContainer) -> None:
    """Capture the login window."""
    from securevault.ui.windows.login_window import LoginWindow

    print("  Capturing Login Window...")
    window = LoginWindow(container=container, on_success=lambda: None)
    window.resize(520, 420)
    window.show()
    QApplication.processEvents()

    pixmap = window.grab()
    pixmap.save(str(SCREENSHOT_DIR / "01_login_window.png"))
    print(f"    Saved: {SCREENSHOT_DIR / '01_login_window.png'}")
    window.close()


def capture_dashboard(container: DependencyContainer) -> None:
    """Capture the dashboard with sample credentials."""
    from securevault.ui.windows.dashboard_window import DashboardWindow

    print("  Capturing Dashboard Window...")

    # Insert sample credentials for the screenshot
    _insert_sample_credentials(container)

    window = DashboardWindow(
        container=container,
        on_logout=lambda: None,
        on_quit=lambda: None,
    )
    window.resize(900, 600)
    window.show()
    QApplication.processEvents()

    pixmap = window.grab()
    pixmap.save(str(SCREENSHOT_DIR / "02_dashboard_window.png"))
    print(f"    Saved: {SCREENSHOT_DIR / '02_dashboard_window.png'}")
    window.close()


def capture_add_credential(container: DependencyContainer) -> None:
    """Capture the add credential dialog."""
    from securevault.ui.dialogs.add_credential_dialog import AddCredentialDialog

    print("  Capturing Add Credential Dialog...")
    dlg = AddCredentialDialog(container=container)
    dlg.resize(480, 520)
    dlg.show()
    QApplication.processEvents()

    pixmap = dlg.grab()
    pixmap.save(str(SCREENSHOT_DIR / "03_add_credential_dialog.png"))
    print(f"    Saved: {SCREENSHOT_DIR / '03_add_credential_dialog.png'}")
    dlg.close()


def capture_password_generator(container: DependencyContainer) -> None:
    """Capture the password generator dialog."""
    from securevault.ui.dialogs.password_generator_dialog import PasswordGeneratorDialog

    print("  Capturing Password Generator Dialog...")
    dlg = PasswordGeneratorDialog(container=container)
    dlg.resize(460, 380)
    dlg.show()
    QApplication.processEvents()

    pixmap = dlg.grab()
    pixmap.save(str(SCREENSHOT_DIR / "04_password_generator_dialog.png"))
    print(f"    Saved: {SCREENSHOT_DIR / '04_password_generator_dialog.png'}")
    dlg.close()


def capture_settings(container: DependencyContainer) -> None:
    """Capture the settings window."""
    from securevault.ui.windows.settings_window import SettingsWindow

    print("  Capturing Settings Window...")
    dlg = SettingsWindow(container=container)
    dlg.resize(460, 360)
    dlg.show()
    QApplication.processEvents()

    pixmap = dlg.grab()
    pixmap.save(str(SCREENSHOT_DIR / "05_settings_window.png"))
    print(f"    Saved: {SCREENSHOT_DIR / '05_settings_window.png'}")
    dlg.close()


def _insert_sample_credentials(container: DependencyContainer) -> None:
    """Insert sample credentials into the database for screenshots."""
    import uuid
    from datetime import datetime, timezone

    try:
        db = container.resolve("database_manager")
        conn = db.connection
        cursor = conn.cursor()

        # Check if samples already exist
        cursor.execute("SELECT COUNT(*) FROM credentials")
        count = cursor.fetchone()[0]
        if count > 0:
            print(f"    Database already has {count} credentials, skipping insert")
            return

        samples = [
            ("GitHub", "octocat", "", "https://github.com"),
            ("Gmail", "user@gmail.com", "", "https://mail.google.com"),
            ("AWS Console", "admin", "", "https://aws.amazon.com/console"),
            ("Netflix", "movieFan", "", "https://netflix.com"),
            ("Bank of America", "john.doe", "", "https://bankofamerica.com"),
        ]

        for title, username, _, url in samples:
            cred_id = str(uuid.uuid4())
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute(
                """INSERT INTO credentials
                   (id, title, username, password_encrypted, url, notes_encrypted,
                    category_id, tags, created_at, updated_at, is_favourite, is_archived)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (cred_id, title, username, b"encrypted_placeholder", url,
                 b"", None, "[]", now, now, 0, 0),
            )

        conn.commit()
        print(f"    Inserted {len(samples)} sample credentials for screenshot")
    except Exception as exc:
        print(f"    Warning: Could not insert samples: {exc}")


def main() -> None:
    print("=" * 60)
    print(f"SecureVault Screenshot Capture — {APP_NAME}")
    print("=" * 60)

    print("\n[1] Initializing services...")
    container = init_services()

    print("\n[2] Capturing UI windows...")
    capture_login(container)
    capture_dashboard(container)
    capture_add_credential(container)
    capture_password_generator(container)
    capture_settings(container)

    print(f"\n[3] Done! Screenshots saved to: {SCREENSHOT_DIR}")
    print("    Files:")
    for f in sorted(SCREENSHOT_DIR.glob("*.png")):
        print(f"      - {f.name}")
    print("=" * 60)


if __name__ == "__main__":
    main()
