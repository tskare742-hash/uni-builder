import subprocess
from pathlib import Path

class BaseAdapter:
    name = "base"

    def run(self, command, cwd):
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
        return {
            "status": "success" if result.returncode == 0 else "failed",
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    def validate(self, project_dir):
        return Path(project_dir).is_dir()

    def build(self, project_dir):
        raise NotImplementedError
