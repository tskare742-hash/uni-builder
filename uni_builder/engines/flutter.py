import subprocess
from pathlib import Path

from uni_builder.engines.base import BuildEngine


class FlutterEngine(BuildEngine):
    name = "flutter"

    def build(self, project: Path, release: bool = False) -> Path:
        project = self.validate_project(project)

        if not (project / "pubspec.yaml").is_file():
            raise ValueError("Not a Flutter project: pubspec.yaml missing.")

        subprocess.run(["flutter", "pub", "get"], cwd=project, check=True)

        command = ["flutter", "build", "apk"]
        command.append("--release" if release else "--debug")

        subprocess.run(command, cwd=project, check=True)

        apk = project / "build" / "app" / "outputs" / "flutter-apk"
        apks = sorted(apk.glob("*.apk")) if apk.exists() else []

        if not apks:
            raise FileNotFoundError("Flutter completed but no APK was produced.")

        return apks[0]
