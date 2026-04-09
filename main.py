"""
main.py - AI Resume Analyzer - Main Application Entry Point
Powered by LangChain + Mistral AI
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from resume_parser import parse_resume
from ai_analyzer import (
    get_llm,
    structure_resume,
    analyze_resume,
    compare_with_job_description,
    suggest_matching_jobs,
)
from display import (
    console, print_banner, print_file_info, print_structured_resume,
    print_analysis, print_job_comparison, print_job_suggestions,
    spinner, print_section_divider, ask_yes_no, get_multiline_input,
    print_success, print_error, print_info, print_warning,
)


def save_results(results: dict, output_dir: str = "."):
    """Save analysis results to JSON and Markdown files."""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    json_file = output_path / "resume_analysis.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    md_file = output_path / "resume_analysis_report.md"
    with open(md_file, "w", encoding="utf-8") as f:
        f.write("# 🎯 AI Resume Analysis Report\n\n")
        f.write(f"**File Analyzed:** {results.get('file_name', 'N/A')}\n\n")
        f.write("---\n\n")
        if results.get("analysis"):
            f.write("## Resume Analysis & Feedback\n\n")
            f.write(results["analysis"])
            f.write("\n\n---\n\n")
        if results.get("job_comparison"):
            f.write("## Job Match Analysis\n\n")
            f.write(results["job_comparison"])
            f.write("\n\n---\n\n")
        if results.get("job_suggestions"):
            f.write("## Matching Job Suggestions\n\n")
            f.write(results["job_suggestions"])

    return json_file, md_file


def get_resume_file() -> str:
    """Prompt user for resume file path."""
    console.print()
    console.print("[bold cyan]📁 Enter the path to your resume file (PDF or DOCX):[/bold cyan]")
    while True:
        file_path = console.input("[dim]Path: [/dim]").strip().strip('"').strip("'")
        if not file_path:
            print_error("Please enter a file path.")
            continue
        path = Path(file_path)
        if not path.exists():
            print_error(f"File not found: {file_path}")
            print_info("Please check the path and try again.")
            continue
        if path.suffix.lower() not in (".pdf", ".docx", ".doc"):
            print_error("Unsupported file type. Please use a PDF or DOCX file.")
            continue
        return str(path.resolve())


def show_menu() -> str:
    """Show the main menu and return user choice."""
    console.print()
    console.print("[bold cyan]═══ WHAT WOULD YOU LIKE TO DO? ═══[/bold cyan]")
    console.print("[1] 📊 Full Resume Analysis (Feedback + Improvements)")
    console.print("[2] 🎯 Compare with a Job Description")
    console.print("[3] 💼 Get Matching Job Suggestions")
    console.print("[4] 🚀 Do Everything (Analysis + Job Comparison + Suggestions)")
    console.print("[5] 🔄 Analyze a Different Resume")
    console.print("[6] 💾 Save Results to File")
    console.print("[7] ❌ Exit")
    console.print()
    while True:
        choice = console.input("[bold cyan]Enter your choice (1-7): [/bold cyan]").strip()
        if choice in ("1", "2", "3", "4", "5", "6", "7"):
            return choice
        print_warning("Please enter a number between 1 and 7.")


def run_full_analysis(llm, structured, raw_text, results):
    with spinner("🤖 Analyzing resume with LangChain + Mistral AI...") as progress:
        progress.add_task("", total=None)
        analysis = analyze_resume(llm, structured, raw_text)
    results["analysis"] = analysis
    print_analysis(analysis)
    print_success("Resume analysis complete!")
    return results


def run_job_comparison(llm, structured, raw_text, results):
    console.print()
    console.print("[bold cyan]📋 Enter the Job Description:[/bold cyan]")
    console.print("[dim](Paste the job description below. Type 'END' on a new line when done)[/dim]")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    job_description = "\n".join(lines)

    if not job_description.strip():
        print_warning("No job description entered. Skipping comparison.")
        return results

    job_title = ""
    for line in job_description.split("\n")[:5]:
        if line.strip() and len(line.strip()) < 80:
            job_title = line.strip()
            break

    with spinner("🎯 Comparing resume with job description...") as progress:
        progress.add_task("", total=None)
        comparison = compare_with_job_description(llm, structured, raw_text, job_description)

    results["job_comparison"] = comparison
    results["job_description"] = job_description
    print_job_comparison(comparison, job_title)
    print_success("Job comparison complete!")
    return results


def run_job_suggestions(llm, structured, results):
    with spinner("💼 Finding matching job opportunities...") as progress:
        progress.add_task("", total=None)
        suggestions = suggest_matching_jobs(llm, structured)
    results["job_suggestions"] = suggestions
    print_job_suggestions(suggestions)
    print_success("Job suggestions complete!")
    return results


def main():
    """Main application loop."""
    print_banner()

    # Initialize LangChain LLM
    try:
        print_info("Initializing LangChain + Mistral AI...")
        llm = get_llm(temperature=0.3)
        print_success("LangChain + Mistral AI ready!")
    except ValueError as e:
        print_error(str(e))
        console.print()
        console.print("[bold yellow]Setup Instructions:[/bold yellow]")
        console.print("1. Copy [cyan].env.example[/cyan] to [cyan].env[/cyan]")
        console.print("2. Add your key: [cyan]MISTRAL_API_KEY=your_key_here[/cyan]")
        console.print("3. Get your API key at: [link]https://console.mistral.ai[/link]")
        sys.exit(1)

    # Load resume
    file_path = get_resume_file()
    try:
        with spinner("📄 Reading and parsing your resume...") as progress:
            progress.add_task("", total=None)
            parsed = parse_resume(file_path)
        print_success(f"Successfully parsed: {parsed['file_name']}")
        print_file_info(parsed)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print_error(f"Failed to parse resume: {e}")
        sys.exit(1)

    # Structure resume with AI
    try:
        with spinner("🔍 Structuring resume with LangChain...") as progress:
            progress.add_task("", total=None)
            structured = structure_resume(llm, parsed["raw_text"])
        print_success("Resume structured successfully!")
        print_section_divider()
        print_structured_resume(structured)
    except Exception as e:
        print_error(f"Failed to structure resume: {e}")
        structured = {}

    results = {
        "file_name": parsed["file_name"],
        "file_type": parsed["file_type"],
        "word_count": parsed["word_count"],
        "structured_resume": structured,
    }

    # Main menu loop
    while True:
        choice = show_menu()

        if choice == "1":
            results = run_full_analysis(llm, structured, parsed["raw_text"], results)

        elif choice == "2":
            results = run_job_comparison(llm, structured, parsed["raw_text"], results)

        elif choice == "3":
            results = run_job_suggestions(llm, structured, results)

        elif choice == "4":
            print_section_divider("Running Complete Analysis")
            results = run_full_analysis(llm, structured, parsed["raw_text"], results)
            print_section_divider()
            results = run_job_comparison(llm, structured, parsed["raw_text"], results)
            print_section_divider()
            results = run_job_suggestions(llm, structured, results)
            print_success("🎉 Complete analysis finished!")

        elif choice == "5":
            file_path = get_resume_file()
            try:
                with spinner("📄 Reading resume...") as progress:
                    progress.add_task("", total=None)
                    parsed = parse_resume(file_path)
                print_success(f"Loaded: {parsed['file_name']}")
                print_file_info(parsed)
                with spinner("🔍 Structuring...") as progress:
                    progress.add_task("", total=None)
                    structured = structure_resume(llm, parsed["raw_text"])
                print_structured_resume(structured)
                results = {
                    "file_name": parsed["file_name"],
                    "file_type": parsed["file_type"],
                    "word_count": parsed["word_count"],
                    "structured_resume": structured,
                }
            except Exception as e:
                print_error(f"Error: {e}")

        elif choice == "6":
            if len(results) <= 4:
                print_warning("No analysis results to save yet. Run an analysis first.")
            else:
                try:
                    json_file, md_file = save_results(results)
                    print_success("Results saved!")
                    print_info(f"JSON: {json_file}")
                    print_info(f"Markdown Report: {md_file}")
                except Exception as e:
                    print_error(f"Failed to save: {e}")

        elif choice == "7":
            console.print()
            console.print("[bold cyan]Thank you for using AI Resume Analyzer! Good luck! 🚀[/bold cyan]")
            console.print()
            break


if __name__ == "__main__":
    main()
