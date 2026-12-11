import shutil
import subprocess
from pathlib import Path


class FlutterAdapter:

    name = "Flutter"

    def detect(self, root: Path) -> bool:
        pubspec = root / "pubspec.yaml"
        if not pubspec.is_file():
            return False

        try:
            return "flutter:" in pubspec.read_text(errors="ignore")
        except OSError:
            return False

    def build(self, root: Path, variant="Debug"):
        root = root.resolve()

        flutter = shutil.which("flutter")
        if not flutter:
            return {
                "success": False,
                "error": "Flutter SDK not installed or not in PATH.",
                "apks": []
            }

        commands = [
            [flutter, "pub", "get"],
            [flutter, "build", "apk", "--debug"]
            if variant.lower() == "debug"
            else [flutter, "build", "apk", "--release"]
        ]

        for command in commands:
            try:
                result = subprocess.run(
                    command,
                    check=False,
                    cwd=root,
                    capture_output=True,
                    text=True,
                    timeout=3600,
                    shell=False
                )

                print(result.stdout)
                if result.stderr:
                    print(result.stderr)

                if result.returncode != 0:
                    return {
                        "success": False,
                        "error": result.stderr or result.stdout,
                        "apks": []
                    }

            except (OSError, subprocess.TimeoutExpired) as error:
                return {
                    "success": False,
                    "error": str(error),
                    "apks": []
                }

        output = root / "build" / "app" / "outputs" / "flutter-apk"

        apks = list(output.glob("*.apk")) if output.exists() else []

        return {
            "success": bool(apks),
            "error": None if apks else "No Flutter APK found.",
            "apks": apks
        }
