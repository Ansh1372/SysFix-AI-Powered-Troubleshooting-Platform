"""
Linux Diagnostic Tools

Functions that run actual Linux diagnostic commands.
Each function returns a ToolResult with captured output.
"""

from sysfix.tools.base import run_command, ToolResult


def check_disk_usage() -> ToolResult:
    """Check filesystem disk usage."""
    return run_command("df -h")


def check_disk_large_dirs(path: str = "/") -> ToolResult:
    """Find largest directories under a path."""
    return run_command(f"du -sh {path}/* 2>/dev/null | sort -rh | head -10", timeout=60)


def check_memory() -> ToolResult:
    """Check memory usage."""
    return run_command("free -m")


def check_top_memory_processes() -> ToolResult:
    """List top memory-consuming processes."""
    return run_command("ps aux --sort=-%mem | head -10")


def check_top_cpu_processes() -> ToolResult:
    """List top CPU-consuming processes."""
    return run_command("ps aux --sort=-%cpu | head -10")


def check_cpu_usage() -> ToolResult:
    """Check CPU usage with top snapshot."""
    return run_command("top -bn1 -o %CPU | head -20")


def check_port(port: int) -> ToolResult:
    """Check what process is using a specific port."""
    return run_command(f"lsof -i :{port}")


def check_listening_ports() -> ToolResult:
    """List all listening ports."""
    return run_command("ss -tlnp")


def check_service_status(service: str) -> ToolResult:
    """Check the status of a systemd service."""
    return run_command(f"systemctl status {service} --no-pager")


def check_service_logs(service: str, lines: int = 50) -> ToolResult:
    """Get recent logs for a systemd service."""
    return run_command(f"journalctl -u {service} --no-pager -n {lines}")


def check_permissions(path: str) -> ToolResult:
    """Check file/directory permissions."""
    return run_command(f"ls -la {path}")


def check_file_details(path: str) -> ToolResult:
    """Get detailed file information."""
    return run_command(f"stat {path}")


def check_current_user() -> ToolResult:
    """Check current user and groups."""
    return run_command("id")


def check_dmesg_oom() -> ToolResult:
    """Check for OOM killer events in kernel logs."""
    return run_command("dmesg | grep -i oom | tail -10")


def check_load_average() -> ToolResult:
    """Check system load average."""
    return run_command("uptime")


# Registry of all Linux tools for the executor
LINUX_TOOLS = {
    "df -h": check_disk_usage,
    "free -m": check_memory,
    "ps aux --sort=-%mem | head -10": check_top_memory_processes,
    "ps aux --sort=-%cpu | head -10": check_top_cpu_processes,
    "ss -tlnp": check_listening_ports,
    "uptime": check_load_average,
    "id": check_current_user,
}
