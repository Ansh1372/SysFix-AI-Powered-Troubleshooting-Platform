"""
Spring Boot Diagnostic Module

PLACEHOLDER — structure only, not implemented in Phase 1a.
Will be implemented after Linux, Git, and Docker are complete.
"""

from sysfix.modules.base import BaseModule


class SpringModule(BaseModule):

    @property
    def name(self) -> str:
        return "spring"

    @property
    def description(self) -> str:
        return "Spring Boot application issues (placeholder — not yet implemented)"

    def get_common_issues(self) -> list[dict]:
        return [
            {
                "name": "Startup Failure",
                "keywords": ["spring", "startup", "boot", "application failed to start", "bean", "context"],
                "description": "Spring Boot application fails to start",
            },
            {
                "name": "Port Conflict",
                "keywords": ["8080", "port", "web server failed", "port already in use", "tomcat"],
                "description": "Spring Boot default port conflict",
            },
            {
                "name": "Database Connection Error",
                "keywords": ["datasource", "jdbc", "connection refused", "database", "hibernate", "jpa"],
                "description": "Unable to connect to database",
            },
        ]

    def get_available_tools(self) -> list[str]:
        return [
            "grep -i 'error\\|exception\\|failed' LOG_FILE",
            "lsof -i :8080",
            "cat application.properties",
        ]

    def get_diagnostic_hints(self, sub_type: str) -> str:
        return "Spring Boot module is not yet fully implemented. Basic classification is available."
