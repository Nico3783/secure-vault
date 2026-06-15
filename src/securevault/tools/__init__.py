"""Password tools — generation, strength analysis, health auditing."""

from securevault.tools.password_generator import PasswordGenerator
from securevault.tools.strength_checker import StrengthChecker, StrengthResult
from securevault.tools.entropy import calculate_entropy
from securevault.tools.health_audit import HealthAuditService, HealthReport
from securevault.tools.duplicate_detector import DuplicateDetector, DuplicateGroup
from securevault.tools.reuse_detector import ReuseDetector, ReuseEntry

__all__ = [
    "PasswordGenerator",
    "StrengthChecker",
    "StrengthResult",
    "calculate_entropy",
    "HealthAuditService",
    "HealthReport",
    "DuplicateDetector",
    "DuplicateGroup",
    "ReuseDetector",
    "ReuseEntry",
]
