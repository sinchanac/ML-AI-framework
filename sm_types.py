"""Project-defined safety-mechanism taxonomy.

These types organize candidate mechanisms for research traceability. They are
not an ISO 26262 classification and must be reviewed by a qualified engineer.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyMechanismType:
    code: str
    category: str
    description: str


SM_TYPES = {
    "ECC": SafetyMechanismType("ECC", "detection", "Detect and correct memory data corruption."),
    "PARITY": SafetyMechanismType("PARITY", "detection", "Detect corruption using a parity bit."),
    "CRC": SafetyMechanismType("CRC", "detection", "Detect corruption in communicated data."),
    "LOCKSTEP_COMPARATOR": SafetyMechanismType(
        "LOCKSTEP_COMPARATOR", "detection", "Detect divergent redundant processor execution."
    ),
    "WATCHDOG": SafetyMechanismType("WATCHDOG", "detection", "Detect missing or late software/hardware service."),
    "CLOCK_MONITOR": SafetyMechanismType("CLOCK_MONITOR", "detection", "Detect abnormal clock behavior."),
    "VOLTAGE_MONITOR": SafetyMechanismType("VOLTAGE_MONITOR", "detection", "Detect supply-voltage faults."),
    "ALERT_HANDLER": SafetyMechanismType("ALERT_HANDLER", "control", "Collect, classify, and escalate detected alerts."),
    "ERROR_LOGGER": SafetyMechanismType("ERROR_LOGGER", "control", "Record diagnostic events for analysis."),
    "RESET": SafetyMechanismType("RESET", "mitigation", "Move an affected element toward a defined reset state."),
    "SAFE_STATE": SafetyMechanismType("SAFE_STATE", "mitigation", "Constrain a function to a defined safe behavior."),
    "ISOLATION": SafetyMechanismType("ISOLATION", "mitigation", "Prevent fault propagation across an interface."),
}

VALID_STATUSES = {"candidate", "verified", "rejected"}


def get_sm_type(code: str) -> SafetyMechanismType:
    """Return a registered type or raise a helpful validation error."""
    try:
        return SM_TYPES[code]
    except KeyError as error:
        raise ValueError(f"Unknown SM type '{code}'. Valid codes: {', '.join(sorted(SM_TYPES))}") from error
