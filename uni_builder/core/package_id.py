import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

IGNORED = {
    ".git", ".gradle", "build", "node_modules",
    ".dart_tool", ".venv"
}

def valid_package(value):
    if not value:
        return False
    return bool(re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+",
        value
    ))

def inspect_apk(apk: Path):
    apk = apk.resolve()

    if not apk.is_file():
        return None

    # Android SDK analyzer
    analyzer = shutil.which("apkanalyzer")
    if analyzer:
        try:
            result = subprocess.run(
                [analyzer, "manifest", "application-id", str(apk)],
                check=False,
                capture_output=True, text=True, timeout=30
            )
            value = result.stdout.strip()
            if result.returncode == 0 and valid_package(value):
                return value
        except (OSError, subprocess.TimeoutExpired):
            pass

    # Android build-tools aapt
    aapt = shutil.which("aapt")
    if aapt:
        try:
            result = subprocess.run(
                [aapt, "dump", "badging", str(apk)],
                check=False,
                capture_output=True, text=True, timeout=30
            )
            match = re.search(
                r"^package: name='([^']+)'",
                result.stdout, re.MULTILINE
            )
            if match and valid_package(match.group(1)):
                return match.group(1)
        except (OSError, subprocess.TimeoutExpired):
            pass

    return None

def detect_package_info(root: Path, apk: Path | None = None):
    root = root.resolve()

    if not root.is_dir():
        raise ValueError(f"Project directory not found: {root}")

    if apk:
        actual = inspect_apk(apk)
        if actual:
            return {
                "package_id": actual,
                "source": "built APK",
                "confidence": "verified"
            }

    candidates = []
    namespace = None
    manifest_package = None

    # Parse Android manifests
    for path in root.rglob("AndroidManifest.xml"):
        if IGNORED.intersection(path.parts):
            continue
        try:
            package = ET.parse(path).getroot().attrib.get("package")
            if valid_package(package):
                manifest_package = package
                break
        except (ET.ParseError, OSError):
            pass

    # Inspect Gradle application configuration
    patterns = [
        (
            "applicationId",
            r'\bapplicationId\s*(?:=\s*)?["\']([^"\']+)'
        ),
        (
            "namespace",
            r'\bnamespace\s*(?:=\s*)?["\']([^"\']+)'
        )
    ]

    for filename in ("build.gradle", "build.gradle.kts"):
        for path in root.rglob(filename):
            if IGNORED.intersection(path.parts):
                continue
            try:
                content = path.read_text(errors="ignore")
            except OSError:
                continue

            for kind, pattern in patterns:
                for match in re.finditer(pattern, content):
                    value = match.group(1)
                    if valid_package(value):
                        if kind == "applicationId":
                            candidates.append(value)
                        elif namespace is None:
                            namespace = value

    if candidates:
        unique = list(dict.fromkeys(candidates))
        if len(unique) == 1:
            return {
                "package_id": unique[0],
                "source": "Gradle applicationId",
                "confidence": "high"
            }
        return {
            "package_id": None,
            "candidates": unique,
            "source": "Multiple Gradle applicationId declarations",
            "confidence": "ambiguous"
        }

    if manifest_package:
        return {
            "package_id": manifest_package,
            "source": "Android manifest",
            "confidence": "medium"
        }

    return {
        "package_id": None,
        "namespace": namespace,
        "source": "No definitive application ID found",
        "confidence": "unknown"
    }

def detect_package_id(root: Path):
    return detect_package_info(root)["package_id"]
