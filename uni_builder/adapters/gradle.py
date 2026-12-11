import os
import subprocess
from pathlib import Path


class GradleAdapter:

    name = "Gradle"

    def detect(self, root: Path) -> bool:
        return any(
            (root / name).exists()
            for name in (
                "gradlew",
                "gradlew.bat",
                "build.gradle",
                "build.gradle.kts"
            )
        )

    def build(self, root: Path, variant="Debug"):
        root = root.resolve()

        if os.name == "nt":
            wrapper = root / "gradlew.bat"
            command = [str(wrapper)] if wrapper.exists() else ["gradle"]
        else:
            wrapper = root / "gradlew"
            if wrapper.exists():
                wrapper.chmod(wrapper.stat().st_mode | 0o111)
                command = [str(wrapper)]
            else:
                command = ["gradle"]

        task = f"assemble{variant}"

        command.append(task)

        print(f"\nUNI-Builder: Running {task}")
        print(f"Project: {root}\n")

        try:
            result = subprocess.run(
                command,
                check=False,
                cwd=root,
                text=True,
                capture_output=True,
                timeout=3600,
                shell=False
            )

            print(result.stdout)
            if result.stderr:
                print(result.stderr)

            if result.returncode != 0:
                return {
                    "success": False,
                    "error": f"Gradle exited with code {result.returncode}",
                    "apks": []
                }

            apks = list(
                root.rglob("*.apk")
            )

            apks = [
                apk for apk in apks
                if "build/outputs/apk" in str(apk).replace("\\", "/")
            ]

            return {
                "success": True,
                "error": None,
                "apks": apks
            }

        except (OSError, subprocess.TimeoutExpired) as error:
            return {
                "success": False,
                "error": str(error),
                "apks": []
            }
