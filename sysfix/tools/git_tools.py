"""
Git Diagnostic Tools

Functions that run Git diagnostic commands.
These work on both Windows and Linux since Git is cross-platform.
"""

from sysfix.tools.base import run_command, ToolResult


def git_status(cwd: str | None = None) -> ToolResult:
    """Check working tree status."""
    return run_command("git status", cwd=cwd)


def git_log(count: int = 10, cwd: str | None = None) -> ToolResult:
    """Show recent commits."""
    return run_command(f"git log --oneline -{count}", cwd=cwd)


def git_branch_list(cwd: str | None = None) -> ToolResult:
    """List all branches."""
    return run_command("git branch -a", cwd=cwd)


def git_diff(cwd: str | None = None) -> ToolResult:
    """Show unstaged changes."""
    return run_command("git diff", cwd=cwd)


def git_diff_cached(cwd: str | None = None) -> ToolResult:
    """Show staged changes."""
    return run_command("git diff --cached", cwd=cwd)


def git_remote(cwd: str | None = None) -> ToolResult:
    """Show remote URLs."""
    return run_command("git remote -v", cwd=cwd)


def git_stash_list(cwd: str | None = None) -> ToolResult:
    """List stashed changes."""
    return run_command("git stash list", cwd=cwd)


def git_reflog(count: int = 10, cwd: str | None = None) -> ToolResult:
    """Show reflog for recent HEAD movements."""
    return run_command(f"git reflog -{count}", cwd=cwd)


def git_current_branch(cwd: str | None = None) -> ToolResult:
    """Show the current branch name."""
    return run_command("git branch --show-current", cwd=cwd)


# Registry of Git tools
GIT_TOOLS = {
    "git status": git_status,
    "git log --oneline -10": lambda: git_log(10),
    "git branch -a": git_branch_list,
    "git diff": git_diff,
    "git diff --cached": git_diff_cached,
    "git remote -v": git_remote,
    "git stash list": git_stash_list,
}
