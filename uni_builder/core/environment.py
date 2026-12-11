import os
import shutil
import subprocess
import sys
from pathlib import Path


def check_tool(name, command, version_args=None):
    executable = shutil.which(command)
    if not executable:
        return {"name": name, "status": "MISSING", "path": "-", "version": "-"}

    try:
        result = subprocess.run(
            [executable, *(version_args or ["--version"])],
            check=False,
            capture_output=True, text=True, timeout=15, shell=False
        )
        output = (result.stdout + "\n" + result.stderr).strip()
        version = next(
            (line.strip() for line in output.splitlines() if line.strip()),
            "Installed"
        )
        return {
            "name": name,
            "status": "INSTALLED" if result.returncode == 0 else "CHECK",
            "path": executable,
            "version": version[:100]
        }
    except (OSError, subprocess.SubprocessError) as error:
        return {"name": name, "status": "CHECK", "path": executable, "version": str(error)[:100]}

def inspect_environment():
    tools = [
        ("Python", sys.executable, ["--version"]),
        ("Git", "git", ["--version"]),
        ("Java / JDK", "java", ["-version"]),
        ("Gradle", "gradle", ["--version"]),
        ("Groovy", "groovy", ["--version"]),
        ("Android ADB", "adb", ["version"]),
        ("Node.js", "node", ["--version"]),
        ("npm", "npm", ["--version"]),
        ("Yarn", "yarn", ["--version"]),
        ("pnpm", "pnpm", ["--version"]),
        ("Flutter", "flutter", ["--version"]),
        ("Dart", "dart", ["--version"]),
        ("CMake", "cmake", ["--version"]),
        ("Android Emulator", "emulator", ["-version"]),
        ("Android SDK Manager", "sdkmanager", ["--version"]),
        ("Android APK Analyzer", "apkanalyzer", ["--version"]),
        ("Android AAPT", "aapt", ["version"]),
    ]

    results = [
        check_tool(name, executable, args)
        for name, executable, args in tools
    ]

    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk:
        for candidate in [
            Path.home() / "Android/Sdk",
            Path("/usr/lib/android-sdk"),
        ]:
            if candidate.is_dir():
                sdk = str(candidate)
                break

    results.append({
        "name": "Android SDK",
        "status": "INSTALLED" if sdk and Path(sdk).is_dir() else "MISSING",
        "path": sdk or "-",
        "version": "SDK directory detected" if sdk and Path(sdk).is_dir() else "Not found"
    })

    ndk = Path(sdk) / "ndk" if sdk else None
    results.append({
        "name": "Android NDK",
        "status": "INSTALLED" if ndk and ndk.is_dir() and any(ndk.iterdir()) else "MISSING",
        "path": str(ndk) if ndk else "-",
        "version": "NDK installation detected" if ndk and ndk.is_dir() and any(ndk.iterdir()) else "Not found"
    })

    return results

def connected_devices():
    adb = shutil.which("adb")
    if not adb:
        return []

    try:
        result = subprocess.run(
            [adb, "devices"],
            check=False,
            capture_output=True, text=True, timeout=15, shell=False
        )
        return [
            line.split()[0]
            for line in result.stdout.splitlines()[1:]
            if len(line.split()) >= 2 and line.split()[1] == "device"
        ]
    except (OSError, subprocess.SubprocessError):
        return []
