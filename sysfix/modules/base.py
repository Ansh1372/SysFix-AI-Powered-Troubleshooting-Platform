"""
Base Module

Abstract base class that all diagnostic modules (Linux, Git, Docker, Spring) inherit from.
This is the module registry pattern — when you add a new module (VPN, Nginx, etc.),
you just create a new class and register it. The core workflow never changes.
"""

from abc import ABC, abstractmethod


class BaseModule(ABC):
    """Abstract base for all diagnostic modules."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Module identifier (e.g., 'linux', 'git')."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """One-line description of what this module handles."""
        ...

    @abstractmethod
    def get_common_issues(self) -> list[dict]:
        """
        Return list of common issues this module can diagnose.

        Each issue is a dict:
        {
            "name": "Disk Full",
            "keywords": ["disk", "space", "storage", "no space left"],
            "description": "Disk usage at or near 100%"
        }
        """
        ...

    @abstractmethod
    def get_available_tools(self) -> list[str]:
        """Return list of command-line tools this module uses."""
        ...

    @abstractmethod
    def get_diagnostic_hints(self, sub_type: str) -> str:
        """
        Return extra context to help the planner for a specific issue sub-type.

        Args:
            sub_type: The classified sub-type (e.g., 'disk_full', 'merge_conflict')

        Returns:
            Additional instructions or common patterns for the planner.
        """
        ...

    def get_keywords(self) -> list[str]:
        """Flatten all keywords from common issues. Used by classifier."""
        keywords = []
        for issue in self.get_common_issues():
            keywords.extend(issue.get("keywords", []))
        return keywords
