import json
from pathlib import Path
from uni_builder.adapters.gradle import GradleAdapter

class ReactNativeAdapter:
    name = "React Native / Expo"

    def inspect(self, root):
        p = root / "package.json"
        if not p.is_file():
            return None
        try:
            data = json.loads(p.read_text())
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
            "dependencies": deps
        }

    def detect(self, root):
        return self.inspect(root) is not None

    def build(self, root, variant="Debug"):
        info = self.inspect(root)
        if not info["android"]:
            return {"success": False, "error": "Android project missing. Expo may require prebuild.", "apks": []}
        if not (root / "node_modules").is_dir():
            return {"success": False, "error": "Node dependencies missing. Install them first.", "apks": []}
        return GradleAdapter().build(root / "android", variant)
