"""One migration-scoped write stop stored in the existing WorkItems table."""

from __future__ import annotations

import os

UPGRADE_MAINTENANCE_KEY = "upgrade-maintenance#ris-dev-old-to-ris-dev2"
UPGRADE_MAINTENANCE_TYPE = "UpgradeMaintenanceV1"
ACTIVE = "ACTIVE"
RELEASED = "RELEASED"


class UpgradeMaintenanceActive(RuntimeError):
    """The controlled upgrade maintenance window is active."""


class UpgradeMaintenanceUnavailable(RuntimeError):
    """Maintenance state cannot be verified; writes must not proceed."""


def assert_writes_enabled(_table=None) -> None:
    """Fail closed when the deployment's explicit maintenance switch is on."""
    value = os.environ.get("RIS_UPGRADE_MAINTENANCE_MODE", "false").strip().lower()
    if value not in ("true", "false"):
        raise UpgradeMaintenanceUnavailable("upgrade maintenance mode is malformed")
    if value == "true":
        raise UpgradeMaintenanceActive("RIS is read-only during the upgrade window")


def assert_workers_enabled() -> None:
    value = os.environ.get("RIS_UPGRADE_WORKERS_PAUSED", "false").strip().lower()
    if value not in ("true", "false"):
        raise UpgradeMaintenanceUnavailable("upgrade worker pause flag is malformed")
    if value == "true":
        raise UpgradeMaintenanceActive("RIS workers are paused for the controlled upgrade")


__all__ = [
    "UPGRADE_MAINTENANCE_KEY", "UPGRADE_MAINTENANCE_TYPE", "ACTIVE",
    "RELEASED", "UpgradeMaintenanceActive", "UpgradeMaintenanceUnavailable",
    "assert_writes_enabled", "assert_workers_enabled",
]
