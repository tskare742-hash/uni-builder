from pathlib import Path
from apkbuilder.adapters.capacitor.adapter import CapacitorAdapter

class IonicAdapter(CapacitorAdapter):
    name = "ionic"

    def build(self, project_dir):
        p = Path(project_dir)
        if not (p / "ionic.config.json").exists():
            return {"status": "invalid_project"}
        return super().build(p)
