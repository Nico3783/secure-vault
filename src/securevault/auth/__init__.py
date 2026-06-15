"""Authentication and session management."""

from securevault.auth.master_password_service import MasterPasswordService, MasterPasswordMeta
from securevault.auth.session_manager import SessionManager, Session
from securevault.auth.vault_unlock_service import VaultUnlockService
from securevault.auth.login_attempt_tracker import LoginAttemptTracker
from securevault.auth.auto_lock_service import AutoLockService
from securevault.auth.inactivity_monitor import InactivityMonitor

__all__ = [
    "MasterPasswordService",
    "MasterPasswordMeta",
    "SessionManager",
    "Session",
    "VaultUnlockService",
    "LoginAttemptTracker",
    "AutoLockService",
    "InactivityMonitor",
]
