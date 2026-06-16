"""
Base Tool

Foundation for all tool execution. Handles subprocess calls
with timeouts, error capture, and structured output.

This will be used by Linux, Git, Docker, and Spring tools in Phase 2.
"""

import subprocess
import time
from dataclasses import dataclass, field

from sysfix.config import settings
from sysfix.logger import logger


@dataclass
class ToolResult:
    """Structured result from a tool execution."""
    command: str
    stdout: str = ""
    stderr: str = ""
    return_code: int = -1
    success: bool = False
    duration: float = 0.0
    error: str = ""

    def to_dict(self) -> dict:
        return {
            "command": self.command,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "return_code": self.return_code,
            "success": self.success,
            "duration": round(self.duration, 2),
            "error": self.error,
        }


def run_command(
    command: str,
    timeout: int = 30,
    shell: bool = True,
    cwd: str | None = None,
    use_wsl: bool = False,
) -> ToolResult:
    """
    Execute a shell command safely with timeout and output capture.

    Args:
        command: The command string to execute.
        timeout: Maximum seconds to wait (default 30).
        shell: Whether to use shell execution (default True).
        cwd: Working directory for the command.
        use_wsl: Whether to wrap the command in WSL (if configured).

    Returns:
        ToolResult with stdout, stderr, return code, and timing.
    """
    actual_command = command
    if use_wsl and settings.USE_WSL:
        # Escape double quotes for bash -c
        escaped_command = command.replace('"', '\\"')
        actual_command = f'wsl -- bash -c "{escaped_command}"'
        logger.debug(f"Wrapped command in WSL: {actual_command}")

    logger.info(f"Running command: {actual_command}")
    start = time.time()

    try:
        result = subprocess.run(
            actual_command,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
        duration = time.time() - start

        tool_result = ToolResult(
            command=command,
            stdout=result.stdout.strip(),
            stderr=result.stderr.strip(),
            return_code=result.returncode,
            success=result.returncode == 0,
            duration=duration,
        )

        logger.info(f"Command completed: rc={result.returncode}, {duration:.2f}s")
        logger.debug(f"stdout: {result.stdout[:500]}")

        return tool_result

    except subprocess.TimeoutExpired:
        duration = time.time() - start
        logger.warning(f"Command timed out after {timeout}s: {command}")
        return ToolResult(
            command=command,
            return_code=-1,
            success=False,
            duration=duration,
            error=f"Command timed out after {timeout} seconds",
        )

    except Exception as e:
        duration = time.time() - start
        logger.error(f"Command failed: {command} — {e}")
        return ToolResult(
            command=command,
            return_code=-1,
            success=False,
            duration=duration,
            error=str(e),
        )
