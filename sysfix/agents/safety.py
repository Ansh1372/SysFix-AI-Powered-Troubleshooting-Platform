"""
Safety Agent

Classifies commands into three tiers:
  - SAFE: Auto-execute (read-only, non-destructive)
  - APPROVAL: Needs user confirmation before execution
  - BLOCKED: Never execute, ever

This is the gate between planning and execution.
"""

from sysfix.config import settings
from sysfix.logger import logger


class SafetyLevel:
    SAFE = "safe"
    APPROVAL = "approval_required"
    BLOCKED = "blocked"


def classify_command(command: str) -> str:
    """
    Classify a command's safety level.

    Args:
        command: The command string to classify.

    Returns:
        SafetyLevel constant: 'safe', 'approval_required', or 'blocked'
    """
    cmd_lower = command.lower().strip()

    # --- BLOCKED: Never run these ---
    for pattern in settings.BLOCKED_COMMANDS:
        if pattern.lower() in cmd_lower:
            logger.warning(f"BLOCKED command detected: {command}")
            return SafetyLevel.BLOCKED

    # --- APPROVAL REQUIRED: Ask user first ---
    for pattern in settings.APPROVAL_REQUIRED_PATTERNS:
        if pattern.lower() in cmd_lower:
            logger.info(f"Approval required for: {command}")
            return SafetyLevel.APPROVAL

    # --- SAFE: Read-only / diagnostic commands ---
    logger.debug(f"Command classified as safe: {command}")
    return SafetyLevel.SAFE


def is_safe(command: str) -> bool:
    """Quick check if a command is safe to auto-execute."""
    return classify_command(command) == SafetyLevel.SAFE


def is_blocked(command: str) -> bool:
    """Quick check if a command is blocked."""
    return classify_command(command) == SafetyLevel.BLOCKED


def get_safety_summary(command: str) -> dict:
    """Get a detailed safety classification for display."""
    level = classify_command(command)
    descriptions = {
        SafetyLevel.SAFE: "Read-only diagnostic command, safe to execute.",
        SafetyLevel.APPROVAL: "This command makes changes. User approval required.",
        SafetyLevel.BLOCKED: "DANGEROUS command. Execution blocked.",
    }
    return {
        "command": command,
        "level": level,
        "description": descriptions[level],
        "auto_execute": level == SafetyLevel.SAFE,
    }
