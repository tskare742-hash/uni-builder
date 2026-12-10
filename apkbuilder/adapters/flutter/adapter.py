from pathlib import Path
from apkbuilder.adapters.base import BaseAdapter

class FlutterAdapter(BaseAdapter):
    name = "flutter"

    def build(self, project_dir):
        p = Path(project_dir)
        if not (p / "pubspec.yaml").exists():
            return {"status": "invalid_project"}
        return self.run(["flutter", "build", "apk", "--release"], p)
