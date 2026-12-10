from pathlib import Path
import subprocess
import typer
from rich.console import Console
from rich.table import Table

from uni_builder.core.scanner import scan_project
from uni_builder.core.package_id import detect_package_id
from uni_builder.core.detector import detect_project
from uni_builder.engines import GradleEngine, FlutterEngine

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

        console.print(
            f"\n[green]Detected {len(info['technologies'])} technologies.[/green]"
        )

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
    release: bool = typer.Option(False, "--release", help="Build release APK"),
):
    """Automatically build an Android APK."""
    try:
        info = detect_project(project)
        technologies = info["technologies"]

        if "Flutter" in technologies:
            engine = FlutterEngine()
        elif "Gradle" in technologies or "Android Native" in technologies:
            engine = GradleEngine()
        else:
            console.print("[red]Unsupported Android project technology.[/red]")
            raise typer.Exit(1)

        console.print(f"[cyan]Selected engine: {engine.name}[/cyan]")
        console.print("[yellow]Starting APK build...[/yellow]")

        apk = engine.build(project, release=release)

        console.print(f"\n[green]APK successfully built: {apk}[/green]")

    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        console.print(f"[red]Build failed: {exc}[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
