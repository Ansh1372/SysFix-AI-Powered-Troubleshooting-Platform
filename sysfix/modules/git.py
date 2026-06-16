"""
Git Diagnostic Module

Handles: Merge Conflicts, Detached HEAD, Push Rejected, Pull Failure, Branch Problems.
"""

from sysfix.modules.base import BaseModule


class GitModule(BaseModule):

    @property
    def name(self) -> str:
        return "git"

    @property
    def description(self) -> str:
        return "Git repository issues — merges, branches, push/pull, HEAD state"

    def get_common_issues(self) -> list[dict]:
        return [
            {
                "name": "Merge Conflict",
                "keywords": ["merge", "conflict", "CONFLICT", "merge conflict", "unmerged", "both modified"],
                "description": "Conflicting changes between branches during merge",
            },
            {
                "name": "Detached HEAD",
                "keywords": ["detached", "HEAD", "detached HEAD", "not on any branch", "no branch"],
                "description": "HEAD is not pointing to a branch",
            },
            {
                "name": "Push Rejected",
                "keywords": ["push", "rejected", "non-fast-forward", "push rejected", "failed to push", "remote rejected"],
                "description": "Git push was rejected by the remote",
            },
            {
                "name": "Pull Failure",
                "keywords": ["pull", "fetch", "pull failed", "cannot pull", "diverged", "pull failure"],
                "description": "Git pull failed or produced unexpected results",
            },
            {
                "name": "Branch Problems",
                "keywords": ["branch", "checkout", "switch", "delete branch", "branch not found", "tracking"],
                "description": "Issues with branch operations",
            },
        ]

    def get_available_tools(self) -> list[str]:
        return [
            "git status",
            "git log --oneline -10",
            "git branch -a",
            "git diff",
            "git diff --cached",
            "git remote -v",
            "git stash list",
            "git reflog -10",
        ]

    def get_diagnostic_hints(self, sub_type: str) -> str:
        hints = {
            "merge_conflict": (
                "List conflicted files with git status. "
                "Show the diff to understand the conflict. "
                "Check which branches are being merged."
            ),
            "detached_head": (
                "Check git log to see where HEAD is. "
                "Check if there are uncommitted changes. "
                "Determine which branch the user should be on."
            ),
            "push_rejected": (
                "Check if remote has new commits (git fetch + git log). "
                "Check remote URL is correct. "
                "Check if branch tracking is set up."
            ),
            "pull_failure": (
                "Check for local uncommitted changes. "
                "Check if the remote branch exists. "
                "Check for diverged history."
            ),
            "branch_problems": (
                "List all branches. "
                "Check current branch. "
                "Verify remote tracking configuration."
            ),
        }
        return hints.get(sub_type, "Check git status and recent log.")
