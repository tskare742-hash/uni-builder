import json
import subprocess

from uni_builder.adapters.gradle import GradleAdapter


class ReactNativeAdapter:
    name = "React Native / Expo"

    def inspect(self, root):
        package = root / "package.json"

        if not package.is_file():
            return None

        try:
            data = json.loads(package.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

        deps = {}
        deps.update(data.get("dependencies", {}))
        deps.update(data.get("devDependencies", {}))

        if "expo" in deps:
            framework = "Expo"
        elif "react-native" in deps:
            framework = "React Native"
        else:
            return None

        return {
            "framework": framework,
            "android": (root / "android").is_dir(),
            "dependencies": deps,
        }

    def detect(self, root):
        return self.inspect(root) is not None

    def build(self, root, variant="Debug"):
        info = self.inspect(root)

        if not info:
            return {
                "success": False,
                "error": "React Native project not detected.",
                "apks": [],
            }

        if not (root / "node_modules").is_dir():
            return {
                "success": False,
                "error": "Node dependencies missing.",
                "apks": [],
            }

        if info["framework"] == "Expo" and not info["android"]:
            try:
                subprocess.run(
                    [
                        "npx",
                        "expo",
                        "prebuild",
                        "--platform",
                        "android",
                        "--non-interactive",
                    ],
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

        if not (root / "android").is_dir():
            return {
                "success": False,
                "error": "Android project missing.",
                "apks": [],
            }

        return GradleAdapter().build(root / "android", variant)
