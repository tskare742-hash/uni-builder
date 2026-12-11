import json
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from uni_builder.adapters.registry import create_default_registry
from uni_builder.core.artifacts import verify_apk
from uni_builder.core.detector import detect_project

IGNORED = {
    ".git", ".venv", "node_modules", "build",
    "dist", "__pycache__"
}


def execute(command, cwd):
    subprocess.run(
        command,
        cwd=cwd,
        check=True,
        shell=False,
        timeout=3600,
    )


def install_dependencies(project):
    if not (project / "package.json").is_file():
        return

    if (project / "node_modules").is_dir():
        return

    if (project / "pnpm-lock.yaml").is_file():
        command = ["pnpm", "install", "--frozen-lockfile"]
    elif (project / "yarn.lock").is_file():
        command = ["yarn", "install", "--frozen-lockfile"]
    elif (project / "package-lock.json").is_file():
        command = ["npm", "ci"]
    else:
        command = ["npm", "install"]

    execute(command, project)


def find_apks(project, candidates=None):
    results = []

    for candidate in candidates or []:
        apk = Path(candidate).resolve()

        if apk.is_file() and apk.suffix.lower() == ".apk":
            results.append(apk)

    if not results:
        for apk in project.rglob("*.apk"):
            relative = apk.relative_to(project)

            if IGNORED.intersection(relative.parts):
                continue

            results.append(apk.resolve())

    return sorted(
        set(results),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )


def sign_apk(apk):
    keystore = os.getenv("UNI_BUILDER_KEYSTORE")

    if not keystore:
        return apk

    alias = os.getenv("UNI_BUILDER_KEY_ALIAS")
    store_password = os.getenv("UNI_BUILDER_STORE_PASSWORD")
    key_password = os.getenv("UNI_BUILDER_KEY_PASSWORD")

    if not all((alias, store_password, key_password)):
        raise ValueError(
            "Signing configuration is incomplete. Set all required "
            "UNI_BUILDER_KEY_* and UNI_BUILDER_STORE_PASSWORD variables."
        )

    if not Path(keystore).is_file():
        raise FileNotFoundError(
            "Configured signing keystore does not exist."
        )

    signer = shutil.which("apksigner")

    if not signer:
        raise RuntimeError(
            "Android apksigner is required for signing."
        )

    signed = apk.with_name(apk.stem + "-signed.apk")

    execute(
        [
            signer,
            "sign",
            "--ks", keystore,
            "--ks-key-alias", alias,
            "--ks-pass", "env:UNI_BUILDER_STORE_PASSWORD",
            "--key-pass", "env:UNI_BUILDER_KEY_PASSWORD",
            "--out", str(signed),
            str(apk),
        ],
        apk.parent,
    )

    execute(
        [signer, "verify", "--verbose", str(signed)],
        apk.parent,
    )

    return signed


def build_project(root: Path, variant="Debug"):
    root = Path(root).expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Project directory does not exist: {root}")

    if variant.lower() not in ("debug", "release"):
        raise ValueError("Build variant must be Debug or Release.")

    started = time.time()
    timestamp = datetime.now().astimezone().isoformat()

    report = {
        "project": str(root),
        "release": variant.lower() == "release",
        "variant": variant.lower(),
        "started_at": timestamp,
        "report_version": "2.0",
        "output_directory": str(root / "dist" / "apk"),
        "apk_size_bytes": 0,
        "status": "failed",
        "technology": [],
        "adapter": None,
        "apk": None,
        "signed": False,
        "verification": None,
        "duration_seconds": 0,
        "error": None,
    }

    try:
        info = detect_project(root)

        if not info["supported"]:
            raise ValueError("Unsupported project technology.")

        report["technology"] = info["technologies"]

        install_dependencies(root)

        registry = create_default_registry()
        adapter = registry.get_adapter(root)

        report["adapter"] = adapter.name

        print(f"\nUNI-Builder adapter: {adapter.name}")
        print(f"Project: {root}")
        print(f"Variant: {variant}\n")

        result = adapter.build(root, variant)

        if not isinstance(result, dict):
            raise TypeError(
                "Adapter returned an invalid build result."
            )

        if not result.get("success"):
            raise RuntimeError(
                result.get("error") or "Android build failed."
            )

        apks = find_apks(root, result.get("apks"))

        if not apks:
            raise FileNotFoundError(
                "Build completed without producing an APK."
            )

        output = root / "dist" / "apk"
        output.mkdir(parents=True, exist_ok=True)

        source = apks[0]

        destination = output / (
            f"{source.stem}-"
            f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            f"{source.suffix}"
        )

        shutil.copy2(source, destination)

        verification = verify_apk(destination)

        if not verification["valid"]:
            raise RuntimeError(
                f"APK validation failed: {verification.get('error')}"
            )

        signed_apk = sign_apk(destination)

        if signed_apk != destination:
            verification = verify_apk(signed_apk)

            if not verification["valid"]:
                raise RuntimeError(
                    "Signed APK failed artifact validation."
                )

        report["apk"] = str(signed_apk)
        report["apk_size_bytes"] = signed_apk.stat().st_size
        report["signed"] = signed_apk != destination
        report["verification"] = verification
        report["status"] = "success"

        return {
            "success": True,
            "apk": signed_apk,
            "apks": [signed_apk],
            "adapter": adapter.name,
            "verification": verification,
        }

    except (
        ValueError,
        OSError,
        RuntimeError,
        TypeError,
        subprocess.SubprocessError,
    ) as exc:
        report["error"] = str(exc)
        raise

    finally:
        report["duration_seconds"] = round(
            time.time() - started, 2
        )

        output = root / "dist"
        output.mkdir(parents=True, exist_ok=True)

        report_path = output / "build-report.json"
        report_path.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )
