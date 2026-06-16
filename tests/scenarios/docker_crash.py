"""
Docker Crash Scenario Generator

Starts a Docker container that continuously crashes and restarts.
Used to test SysFix's Docker diagnostic capabilities.
"""

import subprocess


def create_scenario():
    """Create a crashing Docker container."""
    container_name = "sysfix-crashing-app"

    print(f"Creating Docker crash scenario: {container_name}")

    # Remove existing if any
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)

    print("\nStarting container that will exit immediately...")
    result = subprocess.run([
        "docker", "run", "-d",
        "--name", container_name,
        "--restart", "always",
        "alpine",
        "sh", "-c", "echo 'Starting application...' && sleep 1 && echo 'FATAL: Missing database connection string' && exit 1"
    ], capture_output=True, text=True)

    if result.returncode == 0:
        print("\n[OK] Scenario created successfully!")
        print("To test SysFix, run:")
        print(f'sysfix diagnose "docker container {container_name} keeps restarting"')
    else:
        print("\n[FAIL] Failed to create Docker container.")
        print("Make sure Docker Desktop is running.")
        print(result.stderr)


if __name__ == "__main__":
    create_scenario()
