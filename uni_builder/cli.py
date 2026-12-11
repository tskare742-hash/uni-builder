import json
import subprocess
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from uni_builder.core.artifacts import verify_apk
from uni_builder.core.detector import detect_project
from uni_builder.core.environment import inspect_environment
from uni_builder.core.package_id import detect_package_id
from uni_builder.core.pipeline import run_build
from uni_builder.core.scanner import scan_project
from uni_builder.integrations.adb import ADBManager

app = typer.Typer(
    help="UNI-Builder: Universal Android APK Builder"
)

console = Console()


@app.command()
def scan(project: Path):
    """Scan project files and identify technologies."""
    try:
        info = scan_project(project)
        package = detect_package_id(project)

        table = Table(title="UNI-Builder Project Scan")
        table.add_column("Property")
        table.add_column("Result")

        table.add_row("Project", str(info["root"]))
        table.add_row("Package ID", package or "Unknown")

        for tech in info["technologies"]:
            table.add_row("Technology", tech)

        console.print(table)

    except (ValueError, OSError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1)


@app.command()
def detect(project: Path):
    """Automatically detect all project technologies."""
    try:
        info = detect_project(project)

        table = Table(title="UNI-Builder Universal Detection")
        table.add_column("Property", style="cyan")
        table.add_column("Detected Value", style="green")

        table.add_row("Project", info["project"])
        table.add_row("Primary Technology", info["primary"])
        table.add_row("Android Manifest", str(info["android_manifest_found"]))
        table.add_row("Node Package", str(info["package_json_found"]))
        table.add_row("Supported", str(info["supported"]))

        for tech in info["technologies"]:
            table.add_row("Technology", tech)

        console.print(table)


        if not info["supported"]:
            console.print("[yellow]No supported technology detected.[/yellow]")

        if info["build_files"]:
            console.print("\n[cyan]Build/configuration files:[/cyan]")
            for filename in info["build_files"]:
                console.print(f"  {filename}")

    except (ValueError, OSError) as exc:
        console.print(f"[red]Detection failed: {exc}[/red]")
        raise typer.Exit(1)



@app.command()
def build(
    project: Path,
    release: bool = typer.Option(
        False, "--release", help="Build release APK"
    ),
):
    """Build Android APK automatically for supported technologies."""
    try:
        console.print("[cyan]Starting universal APK build...[/cyan]")
        apk = run_build(project, release)
        console.print(f"\n[green]APK successfully created: {apk}[/green]")
        console.print(
            f"[cyan]Build report: {project.resolve() / 'dist' / 'build-report.json'}[/cyan]"
        )
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        console.print(f"[red]Build failed: {exc}[/red]")
        raise typer.Exit(1)




@app.command("devices")
def devices():
    """List connected Android devices."""
    try:
        for device in ADBManager().devices():
            console.print(f"[green]{device}[/green]")
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1)


@app.command("install-apk")
def install_apk(apk: Path, device: str):
    """Install APK on a specified Android device."""
    apk = apk.expanduser().resolve()
    if not apk.is_file() or apk.suffix.lower() != ".apk":
        raise typer.BadParameter("Valid APK file required.")
    try:
        console.print(ADBManager().install(apk, device))
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1)


@app.command("push-apk")
def push_apk(apk: Path, device: str):
    """Transfer APK to Android Downloads directory."""
    apk = apk.expanduser().resolve()
    if not apk.is_file() or apk.suffix.lower() != ".apk":
        raise typer.BadParameter("Valid APK file required.")
    try:
        console.print(ADBManager().push(apk, device))
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1)


@app.command()
def doctor():
    """Check Android development environment requirements."""
    table = Table(title="UNI-Builder Environment Diagnostics")
    table.add_column("Component")
    table.add_column("Status")
    table.add_column("Version")
    table.add_column("Path")
    for item in inspect_environment():
        status = item["status"]
        color = "green" if status == "INSTALLED" else "red"
        table.add_row(item["name"], f"[{color}]{status}[/{color}]", item["version"], item["path"])
    console.print(table)


@app.command()
def verify(apk: Path):
    """Verify APK integrity and Android manifest."""
    result = verify_apk(apk.expanduser())
    console.print_json(json.dumps(result))
    if not result["valid"]:
        raise typer.Exit(1)


@app.command()
def report(project: Path):
    """Display the latest build report for a project."""
    path = project.expanduser().resolve() / "dist" / "build-report.json"
    if not path.is_file():
        console.print("[red]Build report not found.[/red]")
        raise typer.Exit(1)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        console.print_json(json.dumps(data))
    except (OSError, json.JSONDecodeError) as exc:
        console.print(f"[red]Unable to read report: {exc}[/red]")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
