"""
SysFix LangGraph Workflow

Defines the main diagnostic workflow as a LangGraph StateGraph.

Full flow: classify -> plan -> execute -> analyze -> report
"""

from langgraph.graph import StateGraph, END

from sysfix.workflow.state import SysFixState
from sysfix.agents.classifier import classify_node
from sysfix.agents.planner import plan_node
from sysfix.agents.executor import execute_node
from sysfix.agents.analyzer import analyze_node
from sysfix.agents.reporter import report_node
from sysfix.logger import logger


def build_workflow() -> StateGraph:
    """
    Build and compile the SysFix diagnostic workflow.

    Flow: classify -> plan -> execute -> analyze -> report -> END

    Returns:
        Compiled LangGraph workflow ready to invoke.
    """
    builder = StateGraph(SysFixState)

    # --- Add nodes ---
    builder.add_node("classify", classify_node)
    builder.add_node("plan", plan_node)
    builder.add_node("execute", execute_node)
    builder.add_node("analyze", analyze_node)
    builder.add_node("report", report_node)

    # --- Define flow ---
    builder.set_entry_point("classify")
    builder.add_edge("classify", "plan")
    builder.add_edge("plan", "execute")
    builder.add_edge("execute", "analyze")
    builder.add_edge("analyze", "report")
    builder.add_edge("report", END)

    logger.info("Workflow built: classify -> plan -> execute -> analyze -> report")

    return builder.compile()


def run_diagnosis(problem: str) -> dict:
    """
    Run the full diagnostic workflow for a problem.

    Args:
        problem: The user's problem description.

    Returns:
        Final state dict with classification, plan, evidence, analysis, and report.
    """
    logger.info(f"Starting diagnosis: {problem}")

    workflow = build_workflow()

    initial_state: SysFixState = {
        "problem": problem,
    }

    # Run the workflow
    result = workflow.invoke(initial_state)

    logger.info(f"Diagnosis complete: incident_id={result.get('incident_id', 'N/A')}")

    return result
