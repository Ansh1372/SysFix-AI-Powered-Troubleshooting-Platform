"""
Executor Agent

LangGraph node that executes the planned investigation steps.
For each step:
  1. Safety-check the command
  2. If safe -> run it automatically
  3. If approval required -> set flag for CLI to prompt user
  4. If blocked -> skip and record as blocked
  5. Collect output as evidence
"""

from sysfix.tools.base import run_command, ToolResult
from sysfix.agents.safety import classify_command, SafetyLevel
from sysfix.logger import logger
from rich.console import Console
from rich.panel import Panel

console = Console()


def execute_node(state: dict) -> dict:
    """
    LangGraph node: execute planned commands and collect evidence.

    Input state: { "plan", "category", ... }
    Output: updates to { "evidence", "commands_blocked", "commands_need_approval" }
    """
    plan_data = state.get("plan", {})
    steps = plan_data.get("plan", [])

    evidence = []
    blocked_commands = []
    approval_commands = []

    category = state.get("category", "").lower()
    use_wsl_flag = category in ["linux", "docker"]

    logger.info(f"Executing {len(steps)} planned steps (use_wsl={use_wsl_flag})")

    for step in steps:
        if not isinstance(step, dict):
            continue

        command = step.get("command", "")
        action = step.get("action", "")
        step_num = step.get("step", "?")

        # Skip non-command steps
        if not command or command == "manual_check":
            evidence.append({
                "step": step_num,
                "action": action,
                "command": command,
                "result": "Manual check required -- no command to execute.",
                "status": "skipped",
            })
            continue

        # --- Safety check ---
        safety_level = classify_command(command)

        if safety_level == SafetyLevel.BLOCKED:
            logger.warning(f"Step {step_num}: BLOCKED -- {command}")
            blocked_commands.append(command)
            evidence.append({
                "step": step_num,
                "action": action,
                "command": command,
                "result": "BLOCKED: This command is too dangerous to execute.",
                "status": "blocked",
            })
            continue

        if safety_level == SafetyLevel.APPROVAL:
            logger.info(f"Step {step_num}: Needs approval -- {command}")
            approval_commands.append({
                "step": step_num,
                "action": action,
                "command": command,
            })
            evidence.append({
                "step": step_num,
                "action": action,
                "command": command,
                "result": "Skipped: Requires user approval (modifying command).",
                "status": "needs_approval",
            })
            continue

        # --- Execute safe command ---
        logger.info(f"Step {step_num}: Executing -- {command}")
        console.print(Panel(
            f"[bold cyan]{command}[/bold cyan]",
            title=f"[bold green]>> SysFix Tool Execution:[/bold green] {action}",
            border_style="green",
            expand=False
        ))
        tool_result = run_command(command, use_wsl=use_wsl_flag)

        evidence.append({
            "step": step_num,
            "action": action,
            "command": command,
            "stdout": tool_result.stdout,
            "stderr": tool_result.stderr,
            "return_code": tool_result.return_code,
            "success": tool_result.success,
            "duration": tool_result.duration,
            "status": "executed",
            "error": tool_result.error,
        })

        if tool_result.success:
            logger.info(f"Step {step_num}: Success ({tool_result.duration:.2f}s)")
        else:
            logger.warning(
                f"Step {step_num}: Failed (rc={tool_result.return_code}) -- "
                f"{tool_result.error or tool_result.stderr[:100]}"
            )

    logger.info(
        f"Execution complete: {len(evidence)} steps, "
        f"{len(blocked_commands)} blocked, "
        f"{len(approval_commands)} need approval"
    )

    return {
        "evidence": evidence,
        "commands_blocked": blocked_commands,
        "commands_need_approval": approval_commands,
    }
