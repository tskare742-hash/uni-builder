import json
import subprocess

from uni_builder.adapters.gradle import GradleAdapter


class WebWrapperAdapter:
    name = "Capacitor / Ionic / Cordova"

    def inspect(self, root):
        package = root / "package.json"
        deps = {}

        if package.is_file():
            try:
                data = json.loads(package.read_text(encoding="utf-8"))
                deps.update(data.get("dependencies", {}))
                deps.update(data.get("devDependencies", {}))
            except (OSError, ValueError):
                pass

        if (
            (root / "capacitor.config.ts").exists()
            or (root / "capacitor.config.js").exists()
            or "@capacitor/core" in deps
        ):
            return "Capacitor"

        if (
            (root / "ionic.config.json").exists()
            or "@ionic/core" in deps
        ):
            return "Ionic"

        if (
            (root / "config.xml").exists()
            and any("cordova" in name for name in deps)
        ):
            return "Cordova"

        return None

    def detect(self, root):
        return self.inspect(root) is not None

    def build(self, root, variant="Debug"):
        framework = self.inspect(root)

        if not framework:
            return {
                "success": False,
                "error": "Web framework not detected.",
                "apks": [],
            }

        if framework == "Cordova":
            command = [
                "npx",
                "cordova",
                "build",
                "android",
                "--release" if variant.lower() == "release" else "--debug",
            ]

            try:
                subprocess.run(
                    command,
                    cwd=root,
                    check=True,
                    timeout=3600,
                    shell=False,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                return {
                    "success": False,
                    "error": str(exc),
                    "apks": [],
                }

            apks = list(root.rglob("*.apk"))

            return {
                "success": bool(apks),
                "error": None if apks else "No Cordova APK found.",
                "apks": apks,
            }

        android = root / "android"

        if not android.is_dir():
            return {
                "success": False,
                "error": (
                    f"{framework} detected, but Android platform "
                    "is missing."
                ),
                "apks": [],
            }

        try:
            subprocess.run(
                ["npx", "cap", "sync", "android"],
                cwd=root,
                check=True,
                timeout=1800,
                shell=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return {
                "success": False,
                "error": str(exc),
                "apks": [],
            }

        return GradleAdapter().build(android, variant)
