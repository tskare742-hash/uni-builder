import json
import shutil
import subprocess
import zipfile
from pathlib import Path
from datetime import datetime, timezone


OUTPUT = Path.home() / "uni-builder" / "output"
REPORTS = OUTPUT / "reports"


def find_android_tool():
    for tool in ("apkanalyzer", "aapt", "aapt2"):
        path = shutil.which(tool)
        if path:
            return tool, path

    sdk = Path.home() / "Android" / "Sdk"
    for build_tools in sorted((sdk / "build-tools").glob("*"), reverse=True):
        for name in ("apkanalyzer", "aapt", "aapt2"):
            path = build_tools / name
            if path.is_file():
                return name, str(path)

    return None, None


def verify_apk(apk: Path):
    apk = Path(apk).resolve()
    result = {
        "path": str(apk),
        "valid": False,
        "size": 0,
        "package_id": None,
        "verification": "ZIP integrity"
    }

    if not apk.is_file() or apk.suffix.lower() != ".apk":
        result["error"] = "APK file does not exist or has an invalid extension."
        return result

    result["size"] = apk.stat().st_size

    if result["size"] == 0:
        result["error"] = "APK is empty."
        return result

    try:
        with zipfile.ZipFile(apk) as archive:
            bad_file = archive.testzip()
            if bad_file:
                result["error"] = f"Corrupt APK entry: {bad_file}"
                return result

            if "AndroidManifest.xml" not in archive.namelist():
                result["error"] = "AndroidManifest.xml missing."
                return result

    except (zipfile.BadZipFile, OSError) as exc:
        result["error"] = str(exc)
        return result

    tool, executable = find_android_tool()

    if tool:
        try:
            if tool == "apkanalyzer":
                command = [executable, "manifest", "application-id", str(apk)]
            else:
                command = [executable, "dump", "badging", str(apk)]

            checked = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30,
                check=False
            )

            if checked.returncode == 0:
                output = checked.stdout

                if tool == "apkanalyzer":
                    result["package_id"] = output.strip() or None
                else:
                    import re
                    match = re.search(r"package: name='([^']+)'", output)
                    if match:
                        result["package_id"] = match.group(1)

                result["verification"] = tool

        except (OSError, subprocess.TimeoutExpired):
            pass

    result["valid"] = True
    return result


def export_apks(project: Path, apk_paths):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    exported = []
    checks = []

    for apk in apk_paths:
        apk = Path(apk).resolve()
        check = verify_apk(apk)
        checks.append(check)

        if not check["valid"]:
            continue

        destination = OUTPUT / f"{project.name}-{apk.name}"

        if apk != destination:
            shutil.copy2(apk, destination)

        exported.append(destination)

    report = {
        "project": str(project),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "artifacts": [str(p) for p in exported],
        "verification": checks
    }

    report_path = REPORTS / f"{project.name}-build-report.json"
    report_path.write_text(json.dumps(report, indent=2))

    return exported, checks, report_path
