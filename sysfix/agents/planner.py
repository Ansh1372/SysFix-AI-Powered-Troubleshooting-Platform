"""
Planner Agent

LangGraph node that creates a step-by-step investigation plan
based on the classified problem category.
"""

from sysfix.llm.client import llm
from sysfix.llm.prompts import PLANNER_SYSTEM
from sysfix.modules.registry import get_module
from sysfix.logger import logger


def plan_node(state: dict) -> dict:
    """
    LangGraph node: create an investigation plan.

    Input state: { "problem", "category", "sub_type", "confidence" }
    Output: updates to { "plan" }
    """
    problem = state["problem"]
    category = state["category"]
    sub_type = state.get("sub_type", "")
    confidence = state.get("confidence", 0)

    logger.info(f"Planning for category={category}, sub_type={sub_type}")

    # Get module-specific context if available
    module = get_module(category)
    extra_context = ""

    if module:
        hints = module.get_diagnostic_hints(sub_type)
        tools = module.get_available_tools()
        extra_context = (
            f"\n\nModule-specific hints:\n{hints}\n\n"
            f"Available tools for {category}:\n"
            + "\n".join(f"  - {t}" for t in tools)
        )
    else:
        # Unknown category — provide general guidance
        extra_context = (
            "\n\nThis is an UNKNOWN category. No specific module exists.\n"
            "Create a general investigation plan using basic diagnostic commands:\n"
            "  - ping, curl, nslookup (network)\n"
            "  - systemctl, journalctl (services)\n"
            "  - cat, grep, tail (log files)\n"
            "  - ps, top, netstat (processes/network)\n"
            "Keep the plan exploratory."
        )

    user_message = (
        f"Problem: {problem}\n"
        f"Category: {category}\n"
        f"Sub-type: {sub_type}\n"
        f"Classification confidence: {confidence}%"
        f"{extra_context}"
    )

    try:
        result = llm.chat_json(PLANNER_SYSTEM, user_message)
        plan = result.get("plan", [])

        logger.info(f"Generated plan with {len(plan)} steps")

        return {"plan": result}

    except Exception as e:
        logger.error(f"Planning failed: {e}")
        return {
            "plan": {
                "plan": [
                    {
                        "step": 1,
                        "action": "Manual investigation required",
                        "command": "manual_check",
                        "purpose": f"Automated planning failed: {str(e)}",
                        "category": "analysis",
                    }
                ],
                "estimated_time": "unknown",
                "priority": "high",
            }
        }
