"""
SysFix Entry Point

This is the main entry point for the CLI.
Run with: python -m sysfix.main or via the 'sysfix' command after pip install.
"""

from sysfix.cli.app import app

if __name__ == "__main__":
    app()
