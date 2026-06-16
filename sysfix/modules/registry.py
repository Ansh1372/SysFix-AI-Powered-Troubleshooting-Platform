"""
Module Registry

Central registry of all diagnostic modules.
When adding a new module (VPN, Nginx, etc.), register it here.
The core workflow never needs to change.
"""

from sysfix.modules.linux import LinuxModule
from sysfix.modules.git import GitModule
from sysfix.modules.docker import DockerModule
from sysfix.modules.spring import SpringModule
from sysfix.modules.base import BaseModule

# -----------------------------------------------------------
# MODULE REGISTRY
# To add a new module:
#   1. Create the module class in modules/
#   2. Add it here
# The core workflow will pick it up automatically.
# -----------------------------------------------------------

MODULE_REGISTRY: dict[str, BaseModule] = {
    "linux": LinuxModule(),
    "git": GitModule(),
    "docker": DockerModule(),
    "spring": SpringModule(),
}


def get_module(category: str) -> BaseModule | None:
    """Get a module by category name. Returns None if not found."""
    return MODULE_REGISTRY.get(category)


def get_all_categories() -> list[str]:
    """Return list of all supported category names."""
    return list(MODULE_REGISTRY.keys())


def get_all_keywords() -> dict[str, list[str]]:
    """Return category → keywords mapping for classifier context."""
    return {
        name: module.get_keywords()
        for name, module in MODULE_REGISTRY.items()
    }
