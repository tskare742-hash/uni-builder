import os
import shutil
import subprocess
from pathlib import Path

TOOLS = {
    "java": ["java", "-version"],
    "javac": ["javac", "-version"],
    "gradle": ["gradle", "--version"],
    "adb": ["adb", "version"],
    "flutter": ["flutter", "--version"],
    "dart": ["dart", "--version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "yarn": ["yarn", "--version"],
    "pnpm": ["pnpm", "--version"],
    "python": ["python3", "--version"],
    "git": ["git", "--version"],
    "docker": ["docker", "--version"],
    "cmake": ["cmake", "--version"],
    "ninja": ["ninja", "--version"],
    "watchman": ["watchman", "--version"],
    "ionic": ["ionic", "--version"],
    "cordova": ["cordova", "--version"],
}

def detect_tool(name, command):
    executable = shutil.which(command[0])
    if not executable:
        return {"name": name, "status": "missing", "version": None}

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=20
        )
        output = (result.stdout + result.stderr).strip()
        version = next(
            (line.strip() for line in output.splitlines() if line.strip()),
            "Version unavailable"
        )
        return {
            "name": name,
            "status": "available" if result.returncode == 0 else "error",
            "version": version,
            "path": executable
        }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {"name": name, "status": "error", "error": str(exc)}

def scan_environment():
    results = {
        name: detect_tool(name, command)
        for name, command in TOOLS.items()
    }

    sdk = Path(os.environ.get(
        "ANDROID_HOME",
        str(Path.home() / "Android" / "Sdk")
    ))

    results["android_sdk"] = {
        "name": "android_sdk",
        "status": "available" if sdk.is_dir() else "missing",
        "path": str(sdk)
    }

    return results

def print_report():
    results = scan_environment()
    print("\n========== UNI-BUILD ENVIRONMENT ==========")

    for name, result in results.items():
        print(
            f"{name:15} {result['status']:12} "
            f"{result.get('version', result.get('path', ''))}"
        )

    return results
