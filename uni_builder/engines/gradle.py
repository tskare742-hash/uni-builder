import subprocess
from pathlib import Path

from uni_builder.engines.base import BuildEngine


class GradleEngine(BuildEngine):
    name = "gradle"

    def build(self, project: Path, release: bool = False) -> Path:
        project = self.validate_project(project)

        wrapper = project / "gradlew"
        gradle = wrapper if wrapper.is_file() else Path("gradle")

        if wrapper.is_file():
            gradle.chmod(0o755)

        task = "assembleRelease" if release else "assembleDebug"

        subprocess.run(
            [str(gradle), task],
            cwd=project,
            check=True
        )

        apk_dir = project / "app" / "build" / "outputs" / "apk"
        if not apk_dir.exists():
            raise FileNotFoundError("Gradle completed but APK directory was not found.")

        apks = sorted(apk_dir.rglob("*.apk"))
        if not apks:
            raise FileNotFoundError("Gradle completed but no APK was produced.")

        return apks[0]
