"""
Linux Diagnostic Module

Handles: Disk Full, Memory Pressure, CPU Spikes, Permission Denied,
         Port Already In Use, Service Not Running.
"""

from sysfix.modules.base import BaseModule


class LinuxModule(BaseModule):

    @property
    def name(self) -> str:
        return "linux"

    @property
    def description(self) -> str:
        return "Linux system issues — disk, memory, CPU, permissions, ports, services"

    def get_common_issues(self) -> list[dict]:
        return [
            {
                "name": "Disk Full",
                "keywords": ["disk", "space", "storage", "no space left", "disk full", "filesystem", "df"],
                "description": "Disk usage at or near 100%",
            },
            {
                "name": "Memory Pressure",
                "keywords": ["memory", "ram", "oom", "out of memory", "swap", "killed", "memory pressure"],
                "description": "System running low on available memory",
            },
            {
                "name": "CPU Spike",
                "keywords": ["cpu", "load", "high cpu", "100% cpu", "slow", "cpu spike", "load average"],
                "description": "CPU utilization abnormally high",
            },
            {
                "name": "Permission Denied",
                "keywords": ["permission", "denied", "access", "forbidden", "chmod", "chown", "permission denied"],
                "description": "File or directory access denied due to permissions",
            },
            {
                "name": "Port In Use",
                "keywords": ["port", "address already in use", "bind", "EADDRINUSE", "port conflict", "listen"],
                "description": "Network port already occupied by another process",
            },
            {
                "name": "Service Not Running",
                "keywords": ["service", "systemctl", "daemon", "not running", "stopped", "failed", "inactive"],
                "description": "A systemd service is not running or has failed",
            },
        ]

    def get_available_tools(self) -> list[str]:
        return [
            "df -h",
            "du -sh /* 2>/dev/null | sort -rh | head -10",
            "free -m",
            "ps aux --sort=-%mem | head -10",
            "ps aux --sort=-%cpu | head -10",
            "top -bn1 -o %CPU | head -20",
            "lsof -i :PORT",
            "ss -tlnp",
            "systemctl status SERVICE",
            "journalctl -u SERVICE --no-pager -n 50",
            "ls -la PATH",
            "stat PATH",
            "whoami",
            "id",
        ]

    def get_diagnostic_hints(self, sub_type: str) -> str:
        hints = {
            "disk_full": (
                "Check /var/log for large log files. "
                "Check /tmp for stale temp files. "
                "Look for core dumps. "
                "Check if any partition is at 90%+."
            ),
            "memory_pressure": (
                "Check if OOM killer has been triggered (dmesg | grep -i oom). "
                "Identify top memory consumers. "
                "Check swap usage."
            ),
            "cpu_spike": (
                "Identify the process consuming the most CPU. "
                "Check if it's a runaway process or expected load. "
                "Check load average trend."
            ),
            "permission_denied": (
                "Check file ownership and permission bits. "
                "Check if the user is in the correct group. "
                "Check for SELinux or AppArmor denials."
            ),
            "port_in_use": (
                "Identify which process holds the port. "
                "Check if it's the expected service or a conflict. "
                "Consider if the port was released recently (TIME_WAIT)."
            ),
            "service_not_running": (
                "Check service status and recent logs. "
                "Look for config errors in the service unit file. "
                "Check if dependencies are met."
            ),
        }
        return hints.get(sub_type, "Investigate the issue systematically.")
