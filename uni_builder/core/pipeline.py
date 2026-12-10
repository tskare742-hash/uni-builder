import json
import os
import shutil
import subprocess
import time
from pathlib import Path

from uni_builder.core.detector import detect_project

IGNORED = {".git", ".venv", "node_modules", "build", "dist", "__pycache__"}


def execute(command, cwd):
    subprocess.run(command, cwd=cwd, check=True)


def install_dependencies(project, technologies):
    if (project / "package.json").exists():
        if (project / "pnpm-lock.yaml").exists():
            execute(["pnpm", "install", "--frozen-lockfile"], project)
        elif (project / "yarn.lock").exists():
            execute(["yarn", "install", "--frozen-lockfile"], project)
        elif (project / "package-lock.json").exists():
            execute(["npm", "ci"], project)
        else:
            execute(["npm", "install"], project)

    if "Flutter" in technologies:
        execute(["flutter", "pub", "get"], project)

def gradle_build(project, release):
    android = project / "android"
    root = android if android.is_dir() else project
    wrapper = root / "gradlew"
    task = "assembleRelease" if release else "assembleDebug"

    if wrapper.is_file():
        wrapper.chmod(0o755)
        execute([str(wrapper), task], root)
    else:
        execute(["gradle", task], root)


def build_project(project, technologies, release):
    if "Flutter" in technologies:
        execute(
            ["flutter", "build", "apk",
             "--release" if release else "--debug"],
            project
        )

    elif "Cordova" in technologies:
        execute(
            ["npx", "cordova", "build", "android",
             "--release" if release else "--debug"],
            project
        )

    elif "Expo" in technologies:
        execute(
            ["npx", "expo", "prebuild", "--platform", "android",
             "--non-interactive"],
            project
        )
        gradle_build(project, release)

    elif any(x in technologies for x in (
        "React Native", "Capacitor", "Ionic"
    )):
        if "Capacitor" in technologies or "Ionic" in technologies:
            execute(["npx", "cap", "sync", "android"], project)
        gradle_build(project, release)

    elif "Gradle" in technologies or "Android Native" in technologies:
        gradle_build(project, release)

    else:
        raise ValueError("No supported Android build engine found.")


def find_apks(project):
    results = []

    for path in project.rglob("*.apk"):
        if IGNORED.intersection(path.relative_to(project).parts):
            continue
        if "dist" not in path.relative_to(project).parts:
            results.append(path)

    return sorted(results, key=lambda p: p.stat().st_mtime, reverse=True)


def sign_apk(apk):
    keystore = os.getenv("UNI_BUILDER_KEYSTORE")

    if not keystore:
        return apk

    alias = os.getenv("UNI_BUILDER_KEY_ALIAS")
    store_password = os.getenv("UNI_BUILDER_STORE_PASSWORD")
    key_password = os.getenv("UNI_BUILDER_KEY_PASSWORD")

    if not all((alias, store_password, key_password)):
        raise ValueError("Set UNI_BUILDER_KEY_ALIAS, UNI_BUILDER_STORE_PASSWORD and UNI_BUILDER_KEY_PASSWORD.")
        raise ValueError("Set UNI_BUILDER_KEY_ALIAS, UNI_BUILDER_STORE_PASSWORD and UNI_BUILDER_KEY_PASSWORD.")

    if not Path(keystore).is_file():
        raise FileNotFoundError("Configured signing keystore does not exist.")

    if not all((alias, store_password, key_password)):
        raise ValueError("Set UNI_BUILDER_KEY_ALIAS, UNI_BUILDER_STORE_PASSWORD and UNI_BUILDER_KEY_PASSWORD.")
        raise ValueError("Signing configuration is incomplete.")

    signer = shutil.which("apksigner")

    if not signer:
        raise RuntimeError("Android apksigner is required for signing.")

    signed = apk.with_name(apk.stem + "-signed.apk")

    execute(
        [
            signer, "sign",
            "--ks", keystore,
            "--ks-key-alias", alias,
            "--ks-pass", "env:UNI_BUILDER_STORE_PASSWORD",
            "--key-pass", "env:UNI_BUILDER_KEY_PASSWORD",
            "--out", str(signed),
            str(apk)
        ],
        apk.parent
    )

    execute([signer, "verify", "--verbose", str(signed)], apk.parent)

    return signed


def run_build(project, release=False):
    project = Path(project).expanduser().resolve()
    started = time.time()

    report = {
        "project": str(project),
        "release": release,
        "variant": "release" if release else "debug",
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "report_version": "1.0",
        "output_directory": str(project / "dist" / "apk"),
        "apk_size_bytes": 0,
        "status": "failed",
        "technology": [],
        "apk": None,
        "signed": False,
        "duration_seconds": 0,
        "error": None,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "output_directory": str(project / "dist" / "apk")
    }

    try:
        info = detect_project(project)
        technologies = info["technologies"]
        report["technology"] = technologies

        if not info["supported"]:
            raise ValueError("Unsupported project technology.")

        install_dependencies(project, technologies)
        build_project(project, technologies, release)

        apks = find_apks(project)

        if not apks:
            raise FileNotFoundError("Build finished without producing an APK.")

        output = project / "dist" / "apk"
        output.mkdir(parents=True, exist_ok=True)

        apk = apks[0]
        destination = output / f"{apk.stem}-{time.strftime(chr(37)+chr(89)+chr(109)+chr(100)+chr(72)+chr(77)+chr(83))}{apk.suffix}"

        if apk.resolve() != destination.resolve():
            shutil.copy2(apk, destination)

        signed_apk = sign_apk(destination)

        report["apk"] = str(signed_apk)
        report["apk_size_bytes"] = signed_apk.stat().st_size
        report["signed"] = signed_apk != destination
        report["status"] = "success"

        return signed_apk

    except Exception as exc:
        report["error"] = str(exc)
        raise

    finally:
        report["duration_seconds"] = round(time.time() - started, 2)

        output = project / "dist"
        output.mkdir(parents=True, exist_ok=True)

        (output / "build-report.json").write_text(
            json.dumps(report, indent=2)
        )
