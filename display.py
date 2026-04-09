"""
display.py - Beautiful terminal UI using Rich library
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text
from rich.columns import Columns
from rich import box
import json

console = Console()


def print_banner():
    """Print the application banner."""
    banner = """
╔══════════════════════════════════════════════════════════╗
║           🎯  AI RESUME ANALYZER  🎯                     ║
║         Powered by Mistral AI                            ║
║  Analyze • Compare • Improve • Get Hired                 ║
╚══════════════════════════════════════════════════════════╝"""
    console.print(banner, style="bold cyan")
    console.print()


def print_file_info(parsed_resume: dict):
    """Display file information."""
    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 1))
    table.add_column("Key", style="bold yellow")
    table.add_column("Value", style="white")

    table.add_row("📄 File", parsed_resume["file_name"])
    table.add_row("📋 Type", parsed_resume["file_type"])
    table.add_row("📊 Words", str(parsed_resume["word_count"]))
    table.add_row("🔤 Characters", str(parsed_resume["char_count"]))

    console.print(Panel(table, title="[bold cyan]Resume File Info[/bold cyan]", border_style="cyan"))


def print_structured_resume(structured: dict):
    """Display the structured resume data."""
    console.print()
    console.print(Panel("[bold green]📋 STRUCTURED RESUME DATA[/bold green]", border_style="green"))

    # Contact Info
    if "contact_info" in structured and structured["contact_info"]:
        info = structured["contact_info"]
        table = Table(box=box.SIMPLE, show_header=False)
        table.add_column("Field", style="bold yellow", min_width=12)
        table.add_column("Value", style="white")

        fields = {
            "Name": "name", "Email": "email", "Phone": "phone",
            "Location": "location", "LinkedIn": "linkedin",
            "GitHub": "github", "Website": "website"
        }
        for label, key in fields.items():
            val = info.get(key, "")
            if val:
                table.add_row(f"{label}:", val)

        console.print(Panel(table, title="[yellow]👤 Contact Information[/yellow]", border_style="yellow"))

    # Summary
    if structured.get("summary"):
        console.print(Panel(
            structured["summary"],
            title="[blue]📝 Professional Summary[/blue]",
            border_style="blue"
        ))

    # Experience
    if structured.get("experience"):
        exp_text = ""
        for i, exp in enumerate(structured["experience"], 1):
            exp_text += f"[bold]{i}. {exp.get('title', 'N/A')}[/bold] @ {exp.get('company', 'N/A')}\n"
            exp_text += f"   [dim]{exp.get('duration', '')}[/dim]\n"
            for resp in exp.get("responsibilities", [])[:3]:
                exp_text += f"   • {resp}\n"
            exp_text += "\n"
        console.print(Panel(exp_text.strip(), title="[magenta]💼 Experience[/magenta]", border_style="magenta"))

    # Skills
    if structured.get("skills"):
        skills = structured["skills"]
        skills_text = ""
        if skills.get("technical"):
            skills_text += f"[bold cyan]Technical:[/bold cyan] {', '.join(skills['technical'][:10])}\n"
        if skills.get("soft"):
            skills_text += f"[bold green]Soft Skills:[/bold green] {', '.join(skills['soft'][:8])}\n"
        if skills.get("tools"):
            skills_text += f"[bold yellow]Tools:[/bold yellow] {', '.join(skills['tools'][:8])}\n"
        if skills.get("languages"):
            skills_text += f"[bold magenta]Languages:[/bold magenta] {', '.join(skills['languages'][:6])}\n"

        if skills_text:
            console.print(Panel(skills_text.strip(), title="[cyan]🛠️ Skills[/cyan]", border_style="cyan"))

    # Education
    if structured.get("education"):
        edu_text = ""
        for edu in structured["education"]:
            edu_text += f"• [bold]{edu.get('degree', 'N/A')}[/bold] - {edu.get('institution', 'N/A')}"
            if edu.get("year"):
                edu_text += f" ({edu['year']})"
            if edu.get("gpa"):
                edu_text += f" | GPA: {edu['gpa']}"
            edu_text += "\n"
        console.print(Panel(edu_text.strip(), title="[green]🎓 Education[/green]", border_style="green"))


def print_analysis(analysis_text: str):
    """Display the AI analysis."""
    console.print()
    console.print(Panel(
        "[bold yellow]🤖 AI Analysis Complete![/bold yellow]",
        border_style="yellow"
    ))
    md = Markdown(analysis_text)
    console.print(Panel(md, title="[bold yellow]📊 RESUME ANALYSIS & FEEDBACK[/bold yellow]", border_style="yellow"))


def print_job_comparison(comparison_text: str, job_title: str = ""):
    """Display job description comparison."""
    console.print()
    title = f"[bold red]🎯 JOB MATCH ANALYSIS{f': {job_title}' if job_title else ''}[/bold red]"
    md = Markdown(comparison_text)
    console.print(Panel(md, title=title, border_style="red"))


def print_job_suggestions(suggestions_text: str):
    """Display job suggestions."""
    console.print()
    md = Markdown(suggestions_text)
    console.print(Panel(md, title="[bold blue]💼 MATCHING JOB SUGGESTIONS[/bold blue]", border_style="blue"))


def spinner(message: str):
    """Return a spinner progress context."""
    return Progress(
        SpinnerColumn(),
        TextColumn(f"[bold cyan]{message}[/bold cyan]"),
        transient=True,
    )


def print_section_divider(title: str = ""):
    """Print a visual divider."""
    console.print()
    if title:
        console.rule(f"[bold dim]{title}[/bold dim]")
    else:
        console.rule()
    console.print()


def ask_yes_no(question: str) -> bool:
    """Ask a yes/no question."""
    while True:
        answer = console.input(f"[bold cyan]{question} (y/n): [/bold cyan]").strip().lower()
        if answer in ("y", "yes"):
            return True
        elif answer in ("n", "no"):
            return False
        console.print("[red]Please enter 'y' or 'n'[/red]")


def get_multiline_input(prompt: str) -> str:
    """Get multiline input from user."""
    console.print(f"[bold cyan]{prompt}[/bold cyan]")
    console.print("[dim](Enter your text. Type 'END' on a new line when done)[/dim]")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def print_success(message: str):
    console.print(f"[bold green]✅ {message}[/bold green]")


def print_error(message: str):
    console.print(f"[bold red]❌ {message}[/bold red]")


def print_info(message: str):
    console.print(f"[bold blue]ℹ️  {message}[/bold blue]")


def print_warning(message: str):
    console.print(f"[bold yellow]⚠️  {message}[/bold yellow]")
