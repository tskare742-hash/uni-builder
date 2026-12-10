from pathlib import Path
from apkbuilder.adapters.base import BaseAdapter

class ReactNativeAdapter(BaseAdapter):
    name = "react_native"

    def build(self, project_dir):
        p = Path(project_dir)
        if not (p / "package.json").exists():
            return {"status": "invalid_project"}
        android = p / "android"
        if not (android / "gradlew").exists():
            return {"status": "android_project_missing"}
        return self.run(["./gradlew", "assembleRelease"], android)
