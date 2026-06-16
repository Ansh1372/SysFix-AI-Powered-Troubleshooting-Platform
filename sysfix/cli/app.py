"""
SysFix CLI

User-facing command-line interface built with Typer.
All user interaction happens through these commands.
"""

import json
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from sysfix.config import settings
from sysfix.logger import logger

# --- Typer app ---
app = typer.Typer(
    name="sysfix",
    help="AI Operations Assistant -- diagnose Linux, Git, Docker, and Spring Boot issues.",
    add_completion=False,
    rich_markup_mode="rich",
)

console = Console()


# ============================================================
# DIAGNOSE
# ============================================================

@app.command()
def diagnose(
    problem: str = typer.Argument(..., help="Describe the problem to diagnose"),
):
    """
    Diagnose a technical problem.

    Example: sysfix diagnose "docker container keeps restarting"
    """
    from sysfix.workflow.graph import run_diagnosis
    from sysfix.memory.store import save_incident

    console.print()
    console.print(Panel(
        f"[bold]Diagnosing:[/bold] {problem}",
        title="[SysFix]",
        border_style="cyan",
    ))
    console.print()

    with console.status("[cyan]Running diagnostic workflow...", spinner="dots"):
        try:
            result = run_diagnosis(problem)
        except RuntimeError as e:
            console.print(f"[red]Error:[/red] {e}")
            raise typer.Exit(1)
        except Exception as e:
            console.print(f"[red]Unexpected error:[/red] {e}")
            logger.exception("Diagnosis failed")
            raise typer.Exit(1)

    # --- Display Classification ---
    category = result.get("category", "unknown")
    confidence = result.get("confidence", 0)
    sub_type = result.get("sub_type", "")
    status = result.get("status", "planned")
    incident_id = result.get("incident_id", "N/A")

    if confidence >= settings.CONFIDENCE_THRESHOLD:
        conf_color = "green"
    elif confidence >= 50:
        conf_color = "yellow"
    else:
        conf_color = "red"

    classification_text = Text()
    classification_text.append(f"Category: ", style="bold")
    classification_text.append(f"{category.upper()}\n", style="bold cyan")
    classification_text.append(f"Sub-type: ", style="bold")
    classification_text.append(f"{sub_type}\n")
    classification_text.append(f"Confidence: ", style="bold")
    classification_text.append(f"{confidence}%\n", style=f"bold {conf_color}")
    classification_text.append(f"Incident ID: ", style="bold")
    classification_text.append(f"{incident_id}", style="dim")

    console.print(Panel(classification_text, title="[Classification]", border_style="blue"))
    console.print()

    # --- Display Plan ---
    plan_data = result.get("plan", {})
    steps = plan_data.get("plan", [])

    if steps:
        plan_table = Table(
            title="Investigation Plan",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta",
        )
        plan_table.add_column("#", style="dim", width=4)
        plan_table.add_column("Action", style="white", min_width=30)
        plan_table.add_column("Command", style="cyan", min_width=20)
        plan_table.add_column("Purpose", style="dim", min_width=15)

        for step in steps:
            if isinstance(step, dict):
                plan_table.add_row(
                    str(step.get("step", "")),
                    step.get("action", ""),
                    step.get("command", ""),
                    step.get("purpose", ""),
                )

        console.print(plan_table)
        console.print()

    # --- Display Evidence ---
    evidence = result.get("evidence", [])
    if evidence:
        ev_table = Table(
            title="Evidence Collected",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta",
        )
        ev_table.add_column("#", style="dim", width=4)
        ev_table.add_column("Command", style="cyan", min_width=25)
        ev_table.add_column("Status", width=12)
        ev_table.add_column("Output Preview", style="dim", min_width=30)

        for e in evidence:
            st = e.get("status", "")
            if st == "executed" and e.get("success"):
                st_display = "[green]OK[/green]"
            elif st == "executed":
                st_display = "[red]FAIL[/red]"
            elif st == "blocked":
                st_display = "[red]BLOCKED[/red]"
            elif st == "needs_approval":
                st_display = "[yellow]SKIPPED[/yellow]"
            else:
                st_display = f"[dim]{st}[/dim]"

            # Get output preview (first line)
            output = e.get("stdout", "") or e.get("result", "") or e.get("error", "")
            preview = output.split("\n")[0][:60] if output else "-"

            ev_table.add_row(
                str(e.get("step", "")),
                e.get("command", ""),
                st_display,
                preview,
            )

        console.print(ev_table)
        console.print()

    # --- Display Blocked/Approval Commands ---
    blocked = result.get("commands_blocked", [])
    if blocked:
        console.print("[red][BLOCKED][/red] These commands were blocked by the safety gate:")
        for cmd in blocked:
            console.print(f"  [red]x[/red] {cmd}")
        console.print()

    approval = result.get("commands_need_approval", [])
    if approval:
        console.print("[yellow][APPROVAL REQUIRED][/yellow] These commands need your approval:")
        for cmd_info in approval:
            cmd = cmd_info.get("command", cmd_info) if isinstance(cmd_info, dict) else cmd_info
            console.print(f"  [yellow]?[/yellow] {cmd}")
        console.print()

    # --- Display Analysis ---
    analysis = result.get("analysis", {})
    if analysis.get("root_cause"):
        analysis_confidence = analysis.get("confidence", 0)
        if analysis_confidence >= settings.CONFIDENCE_THRESHOLD:
            a_conf_color = "green"
        elif analysis_confidence >= 50:
            a_conf_color = "yellow"
        else:
            a_conf_color = "red"

        analysis_text = Text()
        analysis_text.append("Root Cause: ", style="bold")
        analysis_text.append(f"{analysis['root_cause']}\n", style="white")
        analysis_text.append("Confidence: ", style="bold")
        analysis_text.append(f"{analysis_confidence}%\n", style=f"bold {a_conf_color}")
        if analysis.get("suggested_fix"):
            analysis_text.append("Suggested Fix: ", style="bold")
            analysis_text.append(f"{analysis['suggested_fix']}\n", style="green")
        if analysis.get("explanation"):
            analysis_text.append("Explanation: ", style="bold")
            analysis_text.append(f"{analysis['explanation']}\n", style="dim")

        console.print(Panel(analysis_text, title="[Root Cause Analysis]", border_style="yellow"))
        console.print()

    # --- Display Report Summary ---
    report = result.get("report", {})
    if report.get("summary"):
        console.print(Panel(
            report["summary"],
            title="Summary",
            border_style="green",
        ))
        console.print()

    if report.get("next_steps"):
        console.print(f"[bold]Next Steps:[/bold] {report['next_steps']}")
        console.print()

    # --- Save to database ---
    try:
        save_incident(
            incident_id=incident_id,
            title=problem[:200],
            category=category,
            sub_type=sub_type,
            status=status,
            confidence=analysis.get("confidence", confidence),
            root_cause=analysis.get("root_cause", ""),
        )
    except Exception as e:
        logger.warning(f"Failed to save incident to database: {e}")

    # Status message
    if status == "needs_human_review":
        console.print(
            "[yellow][!] Low confidence -- this diagnosis needs human review.[/yellow]"
        )
    else:
        console.print(f"[green][OK] Report saved:[/green] sysfix/reports/{incident_id}.md")


# ============================================================
# HEALTH
# ============================================================

@app.command()
def health():
    """Check if all SysFix components are working."""
    from sysfix.llm.client import llm
    from sysfix.memory.db import check_database

    console.print()
    console.print(Panel("Running health checks...", title="[SysFix Health]", border_style="cyan"))
    console.print()

    checks = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    checks.add_column("Component", style="bold", width=20)
    checks.add_column("Status", width=10)
    checks.add_column("Details", style="dim")

    # Config check
    has_key = bool(settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your_groq_api_key_here")
    checks.add_row(
        "Config",
        "[green]OK[/green]" if has_key else "[red]FAIL[/red]",
        "API key configured" if has_key else "GROQ_API_KEY not set in .env",
    )

    # Database check
    db_ok = check_database()
    checks.add_row(
        "SQLite",
        "[green]OK[/green]" if db_ok else "[red]FAIL[/red]",
        f"Database at {settings.DB_PATH}" if db_ok else "Database connection failed",
    )

    # Groq API check (only if key is configured)
    if has_key:
        with console.status("[cyan]Checking Groq API..."):
            groq_ok = llm.is_available()
        checks.add_row(
            "Groq API",
            "[green]OK[/green]" if groq_ok else "[red]FAIL[/red]",
            f"Model: {settings.MODEL}" if groq_ok else "API request failed",
        )
    else:
        checks.add_row(
            "Groq API",
            "[yellow]SKIP[/yellow]",
            "Skipped -- no API key configured",
        )

    console.print(checks)
    console.print()


# ============================================================
# HISTORY
# ============================================================

@app.command()
def history(
    limit: int = typer.Option(20, "--limit", "-n", help="Number of incidents to show"),
    category: str = typer.Option(None, "--category", "-c", help="Filter by category"),
):
    """View past incident history."""
    from sysfix.memory.store import list_incidents

    incidents = list_incidents(limit=limit, category=category)

    console.print()

    if not incidents:
        console.print("[dim]No incidents found.[/dim]")
        return

    table = Table(
        title="Incident History",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("ID", style="dim", width=22)
    table.add_column("Category", style="cyan", width=10)
    table.add_column("Title", min_width=30)
    table.add_column("Confidence", width=12, justify="right")
    table.add_column("Status", width=18)
    table.add_column("Date", style="dim", width=16)

    for inc in incidents:
        conf = inc.get("confidence", 0)
        conf_color = "green" if conf >= 70 else "yellow" if conf >= 50 else "red"

        status = inc.get("status", "")
        status_color = {
            "resolved": "green",
            "unresolved": "red",
            "needs_human_review": "yellow",
            "planned": "blue",
        }.get(status, "white")

        table.add_row(
            inc.get("id", ""),
            inc.get("category", ""),
            (inc.get("title", "")[:50] + "...") if len(inc.get("title", "")) > 50 else inc.get("title", ""),
            f"[{conf_color}]{conf}%[/{conf_color}]",
            f"[{status_color}]{status}[/{status_color}]",
            inc.get("created_at", "")[:16],
        )

    console.print(table)
    console.print()


# ============================================================
# STATS
# ============================================================

@app.command()
def stats():
    """View overall diagnostic statistics."""
    from sysfix.memory.store import get_stats

    data = get_stats()

    console.print()

    if data["total"] == 0:
        console.print("[dim]No incidents recorded yet. Run 'sysfix diagnose' first.[/dim]")
        return

    stats_text = Text()
    stats_text.append(f"Issues Diagnosed:   ", style="bold")
    stats_text.append(f"{data['total']}\n")
    stats_text.append(f"Resolved:           ", style="bold")
    stats_text.append(f"{data['resolved']}\n", style="green")
    stats_text.append(f"Unresolved:         ", style="bold")
    stats_text.append(f"{data['unresolved']}\n", style="red")
    stats_text.append(f"Needs Review:       ", style="bold")
    stats_text.append(f"{data['needs_review']}\n", style="yellow")
    stats_text.append(f"Success Rate:       ", style="bold")
    stats_text.append(f"{data['success_rate']}%\n", style="green" if data['success_rate'] >= 80 else "yellow")
    stats_text.append(f"Avg Confidence:     ", style="bold")
    stats_text.append(f"{data['avg_confidence']}%\n")

    console.print(Panel(stats_text, title="[SysFix Statistics]", border_style="cyan"))

    # Category breakdown
    if data["by_category"]:
        cat_table = Table(
            title="By Category", box=box.SIMPLE, show_header=True, header_style="bold"
        )
        cat_table.add_column("Category", style="cyan")
        cat_table.add_column("Count", justify="right")

        for cat, count in data["by_category"].items():
            cat_table.add_row(cat, str(count))

        console.print(cat_table)

    console.print()


# ============================================================
# REPORT
# ============================================================

@app.command()
def report(
    incident_id: str = typer.Argument(..., help="Incident ID to view (e.g., INC-20260617-001234)"),
):
    """View a specific incident report."""
    report_path = settings.REPORTS_DIR / f"{incident_id}.md"

    if not report_path.exists():
        console.print(f"[red]Report not found:[/red] {report_path}")
        raise typer.Exit(1)

    content = report_path.read_text(encoding="utf-8")
    console.print()
    console.print(Panel(content, title=f"[Report] {incident_id}", border_style="green"))
    console.print()
