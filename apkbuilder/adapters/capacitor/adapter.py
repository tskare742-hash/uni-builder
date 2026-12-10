from pathlib import Path
from apkbuilder.adapters.base import BaseAdapter

class CapacitorAdapter(BaseAdapter):
    name = "capacitor"

    def build(self, project_dir):
        p = Path(project_dir)
        if not (p / "capacitor.config.ts").exists() and not (p / "capacitor.config.json").exists():
            return {"status": "invalid_project"}
        result = self.run(["npx", "cap", "sync", "android"], p)
        if result["status"] != "success":
            return result
        android = p / "android"
        if not (android / "gradlew").exists():
            return {"status": "android_project_missing"}
        return self.run(["./gradlew", "assembleRelease"], android)
