"""
Docker Diagnostic Module

Handles: Restart Loops, Container Crashes, Image Pull Failures,
         Port Mapping Issues, Missing Environment Variables.
"""

from sysfix.modules.base import BaseModule


class DockerModule(BaseModule):

    @property
    def name(self) -> str:
        return "docker"

    @property
    def description(self) -> str:
        return "Docker container issues — crashes, restarts, images, ports, env vars"

    def get_common_issues(self) -> list[dict]:
        return [
            {
                "name": "Restart Loop",
                "keywords": ["restart", "restarting", "restart loop", "keeps restarting", "CrashLoopBackOff", "restart policy"],
                "description": "Container keeps restarting repeatedly",
            },
            {
                "name": "Container Crash",
                "keywords": ["crash", "exited", "exit code", "stopped", "died", "container crash", "OOMKilled"],
                "description": "Container exits unexpectedly",
            },
            {
                "name": "Image Pull Failure",
                "keywords": ["pull", "image", "not found", "pull failed", "manifest", "repository", "unauthorized", "image pull"],
                "description": "Unable to pull a Docker image",
            },
            {
                "name": "Port Mapping Issue",
                "keywords": ["port", "publish", "expose", "port mapping", "bind", "address in use", "-p"],
                "description": "Port mapping or exposure problems",
            },
            {
                "name": "Missing Environment Variable",
                "keywords": ["env", "environment", "variable", "config", "missing env", "undefined", "not set"],
                "description": "Required environment variables not set in container",
            },
        ]

    def get_available_tools(self) -> list[str]:
        return [
            "docker ps -a",
            "docker logs CONTAINER --tail 50",
            "docker inspect CONTAINER",
            "docker images",
            "docker stats --no-stream",
            "docker network ls",
            "docker compose config",
        ]

    def get_diagnostic_hints(self, sub_type: str) -> str:
        hints = {
            "restart_loop": (
                "Check container logs for the error causing restarts. "
                "Check restart policy (docker inspect). "
                "Look for missing environment variables or config files. "
                "Check exit code pattern."
            ),
            "container_crash": (
                "Check exit code with docker inspect. "
                "Check logs for stack traces or error messages. "
                "Check resource limits (memory, CPU). "
                "Look for OOMKilled in docker inspect."
            ),
            "image_pull_failure": (
                "Verify image name and tag are correct. "
                "Check Docker Hub / registry connectivity. "
                "Check authentication if private registry. "
                "Try docker pull manually."
            ),
            "port_mapping": (
                "Check which ports are mapped with docker ps. "
                "Check if host port is already in use (lsof -i :PORT). "
                "Verify docker-compose port configuration."
            ),
            "missing_env_var": (
                "Check container environment with docker inspect. "
                "Compare with required env vars in documentation. "
                "Check docker-compose.yml or .env file."
            ),
        }
        return hints.get(sub_type, "Check docker ps and container logs.")
