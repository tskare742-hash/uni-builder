import subprocess
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from uni_builder.core.detector import detect_project
from uni_builder.core.package_id import detect_package_id
from uni_builder.core.pipeline import run_build
from uni_builder.integrations.adb import ADBManager

mcp = FastMCP("UNI-Builder")

@mcp.tool()
def detect_android_project(project: str) -> dict:
    """Detect project technologies and Android build configuration."""
    root = Path(project).expanduser().resolve()
    info = detect_project(root)
    info["package_id"] = detect_package_id(root)
    return info

@mcp.tool()
def build_android_apk(project: str, release: bool = False) -> dict:
    """Build a debug or release Android APK."""
    try:
        apk = run_build(project, release)
        return {"success": True, "apk": str(apk), "report": str(Path(project).resolve() / "dist" / "build-report.json")}
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        return {"success": False, "error": str(exc)}

@mcp.tool()
def list_android_devices() -> dict:
    """List Android devices connected through ADB."""
    result = subprocess.run(["adb", "devices", "-l"], check=False, capture_output=True, text=True, timeout=20)
    return {"success": result.returncode == 0, "devices": result.stdout, "error": result.stderr}

@mcp.tool()
def install_android_apk(apk: str) -> dict:
    """Install an existing APK on a connected Android device."""
    path = Path(apk).expanduser().resolve()
    if not path.is_file() or path.suffix.lower() != ".apk":
        return {"success": False, "error": "Valid APK file not found."}
    result = subprocess.run(["adb", "install", "-r", str(path)], check=False, capture_output=True, text=True, timeout=180)
    return {"success": result.returncode == 0, "output": result.stdout, "error": result.stderr}

@mcp.tool()
def transfer_android_apk(apk: str, device: str) -> dict:
    """Transfer an APK to the Downloads directory of an Android device."""
    path = Path(apk).expanduser().resolve()
    if not path.is_file() or path.suffix.lower() != ".apk":
        return {"success": False, "error": "Valid APK file not found."}
    try:
        output = ADBManager().push(path, device)
        return {"success": True, "output": output}
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        return {"success": False, "error": str(exc)}


@mcp.tool()
def get_build_report(project: str) -> dict:
    """Retrieve the latest UNI-Builder JSON build report."""
    path = Path(project).expanduser().resolve() / "dist" / "build-report.json"
    if not path.is_file():
        return {"success": False, "error": "Build report not found."}
    import json
    return json.loads(path.read_text())

def main():
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
