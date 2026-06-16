"""
Analyzer Agent

LangGraph node that takes collected evidence and performs root cause analysis.
Sends all evidence to the LLM, gets back structured analysis with:
  - Root cause
  - Confidence score
  - Suggested fix
  - Explanation
"""

import json

from sysfix.llm.client import llm
from sysfix.llm.prompts import ANALYZER_SYSTEM
from sysfix.config import settings
from sysfix.logger import logger


def analyze_node(state: dict) -> dict:
    """
    LangGraph node: analyze evidence and identify root cause.

    Input state: { "problem", "category", "sub_type", "evidence", ... }
    Output: updates to { "analysis" }
    """
    problem = state["problem"]
    category = state.get("category", "unknown")
    sub_type = state.get("sub_type", "")
    evidence = state.get("evidence", [])

    logger.info(f"Analyzing {len(evidence)} evidence items for: {problem}")

    # Format evidence for the LLM
    evidence_text = _format_evidence(evidence)

    if not evidence_text.strip():
        logger.warning("No evidence to analyze")
        return {
            "analysis": {
                "root_cause": "Insufficient evidence to determine root cause.",
                "confidence": 0,
                "suggested_fix": "Manually investigate the issue.",
                "explanation": "No commands produced output to analyze.",
                "status": "needs_human_review",
            }
        }

    user_message = (
        f"Problem: {problem}\n"
        f"Category: {category}\n"
        f"Sub-type: {sub_type}\n\n"
        f"Evidence collected:\n\n{evidence_text}"
    )

    try:
        result = llm.chat_json(ANALYZER_SYSTEM, user_message)

        confidence = result.get("confidence", 0)

        # Apply confidence threshold
        if confidence < settings.CONFIDENCE_THRESHOLD:
            result["status"] = "needs_human_review"
        else:
            result["status"] = "analyzed"

        logger.info(
            f"Analysis complete: root_cause='{result.get('root_cause', '')[:80]}', "
            f"confidence={confidence}%"
        )

        return {"analysis": result}

    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return {
            "analysis": {
                "root_cause": f"Analysis failed: {str(e)}",
                "confidence": 0,
                "suggested_fix": "Retry or manually investigate.",
                "explanation": "The LLM analysis step encountered an error.",
                "status": "needs_human_review",
            }
        }


def _format_evidence(evidence: list[dict]) -> str:
    """Format evidence list into readable text for the LLM."""
    sections = []

    for item in evidence:
        step = item.get("step", "?")
        action = item.get("action", "")
        command = item.get("command", "")
        status = item.get("status", "")

        section = f"--- Step {step}: {action} ---\n"
        section += f"Command: {command}\n"
        section += f"Status: {status}\n"

        if status == "executed":
            stdout = item.get("stdout", "")
            stderr = item.get("stderr", "")
            rc = item.get("return_code", -1)
            error = item.get("error", "")

            section += f"Return code: {rc}\n"

            if stdout:
                # Limit output length to avoid token overflow
                truncated = stdout[:2000]
                if len(stdout) > 2000:
                    truncated += "\n... (output truncated)"
                section += f"Output:\n{truncated}\n"

            if stderr:
                section += f"Stderr:\n{stderr[:500]}\n"

            if error:
                section += f"Error: {error}\n"

        elif status == "blocked":
            section += f"Result: {item.get('result', '')}\n"

        elif status == "needs_approval":
            section += f"Result: {item.get('result', '')}\n"

        elif status == "skipped":
            section += f"Result: {item.get('result', '')}\n"

        sections.append(section)

    return "\n".join(sections)
