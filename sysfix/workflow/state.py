"""
SysFix Workflow State

Defines the state schema for the LangGraph workflow.
Every node reads from and writes to this shared state.
"""

from typing import TypedDict, Any


class SysFixState(TypedDict, total=False):
    """
    Shared state flowing through the LangGraph workflow.

    Flow: classify -> plan -> execute -> analyze -> report
    """

    # --- Input ---
    problem: str                # The user's problem description

    # --- Classification ---
    category: str               # linux | git | docker | spring | unknown
    sub_type: str               # Specific issue type (e.g., "disk_full")
    confidence: int             # 0-100 classification confidence
    classification: dict        # Full classification response from LLM

    # --- Planning ---
    plan: dict                  # Investigation plan from planner

    # --- Execution ---
    evidence: list              # Tool execution results (list of dicts)
    commands_blocked: list      # Commands that were blocked by safety gate
    commands_need_approval: list  # Commands that need user approval

    # --- Analysis ---
    analysis: dict              # Root cause analysis from analyzer

    # --- Reporting ---
    incident_id: str            # Unique incident ID (INC-YYYYMMDD-HHMMSS)
    report: dict                # Generated incident report
    status: str                 # planned | investigating | resolved | unresolved | needs_human_review
