import json
from pathlib import Path
from uni_builder.adapters.gradle import GradleAdapter

class WebWrapperAdapter:
    name = "Capacitor / Ionic / Cordova"

    def inspect(self, root):
        p = root / "package.json"
        deps = {}
        if p.is_file():
            try:
                data = json.loads(p.read_text())
                deps.update(data.get("dependencies", {}))
                deps.update(data.get("devDependencies", {}))
            except (OSError, ValueError):
                pass
        if any((root / n).exists() for n in ("capacitor.config.ts", "capacitor.config.js")) or "@capacitor/core" in deps:
            return "Capacitor"
        if (root / "ionic.config.json").exists() or "@ionic/core" in deps:
            return "Ionic"
        if (root / "config.xml").exists() and any("cordova" in x for x in deps):
            return "Cordova"
        return None

    def detect(self, root):
        return self.inspect(root) is not None

    def build(self, root, variant="Debug"):
        framework = self.inspect(root)
        android = root / "android"
        if not android.is_dir():
            return {"success": False, "error": f"{framework} detected, but Android platform is missing. Generate and sync the Android project first.", "apks": []}
        print("Framework:", framework)
        return GradleAdapter().build(android, variant)
