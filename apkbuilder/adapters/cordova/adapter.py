from pathlib import Path
from apkbuilder.adapters.base import BaseAdapter

class CordovaAdapter(BaseAdapter):
    name = "cordova"

    def build(self, project_dir):
        p = Path(project_dir)
        if not (p / "config.xml").exists():
            return {"status": "invalid_project"}
        return self.run(["cordova", "build", "android", "--release"], p)
