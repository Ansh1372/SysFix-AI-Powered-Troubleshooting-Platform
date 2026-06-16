"""
SysFix Configuration

Loads settings from environment variables / .env file.
Single source of truth for all configurable values.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
_project_root = Path(__file__).parent.parent
load_dotenv(_project_root / ".env")


class Settings:
    """Application settings loaded from environment."""

    # --- LLM ---
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    MODEL: str = os.getenv("SYSFIX_MODEL", "llama-3.3-70b-versatile")
    TEMPERATURE: float = 0.1

    # --- Execution ---
    USE_WSL: bool = os.getenv("SYSFIX_USE_WSL", "False").lower() in ("true", "1", "yes")

    # --- Safety ---
    CONFIDENCE_THRESHOLD: int = int(os.getenv("SYSFIX_CONFIDENCE_THRESHOLD", "70"))

    # --- Paths ---
    PROJECT_ROOT: Path = _project_root
    DB_PATH: Path = _project_root / "sysfix" / "data" / "sysfix.db"
    REPORTS_DIR: Path = _project_root / "sysfix" / "reports"
    LOG_DIR: Path = _project_root / "logs"

    # --- Logging ---
    LOG_LEVEL: str = os.getenv("SYSFIX_LOG_LEVEL", "INFO")

    # --- Safety Rules ---
    BLOCKED_COMMANDS: list[str] = [
        "rm -rf /",
        "mkfs",
        "dd if=",
        "shutdown",
        "reboot",
        "format",
        ":(){:|:&};:",
        "mv / ",
        "> /dev/sda",
    ]

    APPROVAL_REQUIRED_PATTERNS: list[str] = [
        "restart",
        "kill",
        "stop",
        "remove",
        "delete",
        "systemctl start",
        "systemctl stop",
        "systemctl restart",
        "docker restart",
        "docker stop",
        "docker rm",
    ]

    @classmethod
    def validate(cls) -> dict[str, bool]:
        """Check if all required settings are configured. Returns status dict."""
        return {
            "groq_api_key": bool(cls.GROQ_API_KEY and cls.GROQ_API_KEY != "your_groq_api_key_here"),
            "database_dir": cls.DB_PATH.parent.exists() or True,  # Will be created
            "reports_dir": cls.REPORTS_DIR.exists() or True,       # Will be created
        }

    @classmethod
    def ensure_dirs(cls):
        """Create required directories if they don't exist."""
        cls.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        cls.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
