"""
Reporter Agent

LangGraph node that generates a structured incident report
from the classification, evidence, analysis, and plan.
"""

import json
from datetime import datetime
from pathlib import Path

from sysfix.llm.client import llm
from sysfix.llm.prompts import REPORTER_SYSTEM
from sysfix.config import settings
from sysfix.logger import logger


def _generate_incident_id() -> str:
    """Generate a unique incident ID based on timestamp."""
    now = datetime.now()
    return f"INC-{now.strftime('%Y%m%d-%H%M%S')}"


def report_node(state: dict) -> dict:
    """
    LangGraph node: generate an incident report.

    Input state: { "problem", "category", "sub_type", "confidence",
                   "plan", "evidence", "analysis", "classification" }
    Output: updates to { "incident_id", "report", "status" }
    """
    problem = state["problem"]
    category = state["category"]
    confidence = state.get("confidence", 0)
    plan = state.get("plan", {})
    classification = state.get("classification", {})
    evidence = state.get("evidence", [])
    analysis = state.get("analysis", {})
    commands_blocked = state.get("commands_blocked", [])
    commands_need_approval = state.get("commands_need_approval", [])

    incident_id = _generate_incident_id()

    logger.info(f"Generating report for {incident_id}")

    # Determine status from analysis
    analysis_status = analysis.get("status", "needs_human_review")
    analysis_confidence = analysis.get("confidence", confidence)

    if analysis_confidence < settings.CONFIDENCE_THRESHOLD:
        status = "needs_human_review"
    elif analysis.get("root_cause") and "insufficient" not in analysis.get("root_cause", "").lower():
        status = "unresolved"  # Diagnosed but not yet fixed
    else:
        status = "needs_human_review"

    # Build evidence summary for the LLM
    evidence_summary = []
    for e in evidence:
        cmd = e.get("command", "")
        st = e.get("status", "")
        if st == "executed" and e.get("success"):
            evidence_summary.append(f"[OK] {cmd}")
        elif st == "executed":
            evidence_summary.append(f"[FAIL] {cmd} (rc={e.get('return_code', '?')})")
        elif st == "blocked":
            evidence_summary.append(f"[BLOCKED] {cmd}")
        elif st == "needs_approval":
            evidence_summary.append(f"[SKIPPED] {cmd} (needs approval)")
        else:
            evidence_summary.append(f"[{st.upper()}] {cmd}")

    user_message = (
        f"Incident ID: {incident_id}\n"
        f"Problem: {problem}\n"
        f"Category: {category}\n"
        f"Classification confidence: {confidence}%\n\n"
        f"Evidence collected:\n" + "\n".join(f"  - {e}" for e in evidence_summary) + "\n\n"
        f"Analysis:\n{json.dumps(analysis, indent=2)}\n\n"
        f"Status: {status}\n"
        f"Blocked commands: {commands_blocked}\n"
        f"Commands needing approval: {[c.get('command', '') for c in commands_need_approval]}"
    )

    try:
        report = llm.chat_json(REPORTER_SYSTEM, user_message)
        report["incident_id"] = incident_id
        report["status"] = status

        # Save report to file
        _save_report(incident_id, report, evidence, analysis)

        logger.info(f"Report generated: {incident_id} (status: {status})")

        return {
            "incident_id": incident_id,
            "report": report,
            "status": status,
        }

    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        fallback_report = {
            "incident_id": incident_id,
            "title": problem[:100],
            "category": category,
            "status": status,
            "confidence": analysis_confidence,
            "summary": f"Problem: {problem}. Root cause: {analysis.get('root_cause', 'undetermined')}.",
            "root_cause": analysis.get("root_cause", "undetermined"),
            "evidence_collected": evidence_summary,
            "fix_applied": analysis.get("suggested_fix", "None"),
            "recommendations": [],
            "next_steps": "Manual investigation required.",
            "notes": f"Report generation error: {str(e)}",
        }
        _save_report(incident_id, fallback_report, evidence, analysis)

        return {
            "incident_id": incident_id,
            "report": fallback_report,
            "status": status,
        }


def _save_report(incident_id: str, report: dict, evidence: list = None, analysis: dict = None):
    """Save report as both JSON and Markdown files."""
    settings.ensure_dirs()

    # Full data JSON (includes raw evidence)
    full_data = {
        "report": report,
        "evidence": evidence or [],
        "analysis": analysis or {},
    }
    json_path = settings.REPORTS_DIR / f"{incident_id}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(full_data, f, indent=2, default=str)

    # Markdown report
    md_path = settings.REPORTS_DIR / f"{incident_id}.md"
    md_content = _to_markdown(report, evidence, analysis)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.info(f"Report saved: {json_path}, {md_path}")


def _to_markdown(report: dict, evidence: list = None, analysis: dict = None) -> str:
    """Convert a report dict to formatted Markdown."""
    lines = [
        f"# Incident Report: {report.get('incident_id', 'N/A')}",
        "",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Category:** {report.get('category', 'N/A')}",
        f"**Status:** {report.get('status', 'N/A')}",
        f"**Confidence:** {report.get('confidence', 'N/A')}%",
        "",
        "## Summary",
        "",
        report.get("summary", "No summary available."),
        "",
    ]

    # Root Cause
    root_cause = report.get("root_cause") or (analysis or {}).get("root_cause")
    if root_cause:
        lines.extend([
            "## Root Cause",
            "",
            root_cause,
            "",
        ])

    # Evidence
    if evidence:
        lines.extend(["## Evidence Collected", ""])
        for e in evidence:
            cmd = e.get("command", "")
            status = e.get("status", "")
            if status == "executed":
                icon = "[OK]" if e.get("success") else "[FAIL]"
                lines.append(f"- {icon} `{cmd}` (rc={e.get('return_code', '?')}, {e.get('duration', 0):.1f}s)")
                stdout = e.get("stdout", "")
                if stdout:
                    # Show first 5 lines of output
                    preview = "\n".join(stdout.split("\n")[:5])
                    lines.append(f"  ```")
                    lines.append(f"  {preview}")
                    lines.append(f"  ```")
            elif status == "blocked":
                lines.append(f"- [BLOCKED] `{cmd}`")
            elif status == "needs_approval":
                lines.append(f"- [SKIPPED] `{cmd}` (needs user approval)")
            elif status == "skipped":
                lines.append(f"- [SKIPPED] `{cmd}`")
        lines.append("")

    # Suggested Fix
    fix = report.get("fix_applied") or (analysis or {}).get("suggested_fix")
    if fix:
        lines.extend([
            "## Suggested Fix",
            "",
            fix,
            "",
        ])

    # Fix commands
    fix_cmds = (analysis or {}).get("fix_commands", [])
    if fix_cmds:
        lines.extend(["### Commands", ""])
        for cmd in fix_cmds:
            lines.append(f"```bash\n{cmd}\n```")
        lines.append("")

    # Recommendations
    recs = report.get("recommendations", [])
    if recs:
        lines.extend(["## Recommendations", ""])
        for rec in recs:
            lines.append(f"- {rec}")
        lines.append("")

    # Next Steps
    next_steps = report.get("next_steps", "")
    if next_steps:
        lines.extend([
            "## Next Steps",
            "",
            next_steps,
            "",
        ])

    # Notes
    notes = report.get("notes", "")
    if notes:
        lines.extend([
            "## Notes",
            "",
            notes,
            "",
        ])

    lines.extend([
        "---",
        "*Generated by SysFix v0.1.0*",
    ])

    return "\n".join(lines)
