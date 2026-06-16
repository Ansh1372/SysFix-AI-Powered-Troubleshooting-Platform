"""
Git Conflict Scenario Generator

Creates a temporary Git repository with a real merge conflict.
Used to test SysFix's Git diagnostic capabilities.
"""

import os
import shutil
import subprocess
from pathlib import Path


def create_scenario():
    """Create a test repository with a merge conflict."""
    scenario_dir = Path("tests/scenarios/data/git_conflict_repo").absolute()

    import stat
    def remove_readonly(func, path, _):
        os.chmod(path, stat.S_IWRITE)
        func(path)

    if scenario_dir.exists():
        shutil.rmtree(scenario_dir, onerror=remove_readonly)

    scenario_dir.mkdir(parents=True)
    os.chdir(scenario_dir)

    print(f"Creating Git conflict scenario in: {scenario_dir}")

    # Initialize repo
    subprocess.run(["git", "init"], check=True, capture_output=True)

    # Initial commit
    with open("config.txt", "w") as f:
        f.write("feature_x_enabled=false\n")
    subprocess.run(["git", "add", "config.txt"], check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], check=True, capture_output=True)

    # Branch A (main)
    with open("config.txt", "w") as f:
        f.write("feature_x_enabled=true\n")
    subprocess.run(["git", "add", "config.txt"], check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Enable feature X in main"], check=True, capture_output=True)

    # Branch B (feature)
    subprocess.run(["git", "checkout", "-b", "feature-branch", "HEAD~1"], check=True, capture_output=True)
    with open("config.txt", "w") as f:
        f.write("feature_x_enabled=experimental\n")
    subprocess.run(["git", "add", "config.txt"], check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Enable feature X in feature branch"], check=True, capture_output=True)

    # Checkout main and attempt merge
    subprocess.run(["git", "checkout", "master"], capture_output=True)  # try master
    subprocess.run(["git", "checkout", "main"], capture_output=True)    # try main

    print("\nTriggering merge conflict...")
    result = subprocess.run(["git", "merge", "feature-branch"], capture_output=True, text=True)

    if "CONFLICT" in result.stdout or "CONFLICT" in result.stderr:
        print("\n[OK] Scenario created successfully!")
        print("To test SysFix, run:")
        print(f"cd {scenario_dir}")
        print('sysfix diagnose "git merge conflict"')
    else:
        print("\n[FAIL] Failed to create conflict.")
        print(result.stdout)
        print(result.stderr)


if __name__ == "__main__":
    create_scenario()
