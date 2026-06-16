"""
Docker Diagnostic Tools

Functions that run Docker diagnostic commands.
Works on both Windows (Docker Desktop) and Linux.
"""

from sysfix.tools.base import run_command, ToolResult


def docker_ps_all() -> ToolResult:
    """List all containers (running and stopped)."""
    return run_command("docker ps -a --format 'table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Image}}\t{{.Ports}}'")


def docker_ps_running() -> ToolResult:
    """List only running containers."""
    return run_command("docker ps --format 'table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Image}}'")


def docker_logs(container: str, lines: int = 50) -> ToolResult:
    """Get recent logs from a container."""
    return run_command(f"docker logs {container} --tail {lines}", timeout=15)


def docker_inspect(container: str) -> ToolResult:
    """Inspect container configuration."""
    return run_command(f"docker inspect {container}", timeout=15)


def docker_images() -> ToolResult:
    """List local Docker images."""
    return run_command("docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'")


def docker_stats() -> ToolResult:
    """Get container resource usage (one-shot)."""
    return run_command("docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'")


def docker_network_list() -> ToolResult:
    """List Docker networks."""
    return run_command("docker network ls")


def docker_check_running() -> ToolResult:
    """Check if Docker daemon is running."""
    return run_command("docker info", timeout=10)


# Registry of Docker tools
DOCKER_TOOLS = {
    "docker ps -a": docker_ps_all,
    "docker ps": docker_ps_running,
    "docker images": docker_images,
    "docker stats --no-stream": docker_stats,
    "docker network ls": docker_network_list,
    "docker info": docker_check_running,
}
