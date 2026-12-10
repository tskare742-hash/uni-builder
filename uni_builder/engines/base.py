from abc import ABC, abstractmethod
from pathlib import Path


class BuildEngine(ABC):
    name = "base"

    @abstractmethod
    def build(self, project: Path, release: bool = False) -> Path:
        """Build an Android APK and return its path."""
        raise NotImplementedError

    @staticmethod
    def validate_project(project: Path) -> Path:
        project = project.expanduser().resolve()
        if not project.is_dir():
            raise ValueError(f"Project directory not found: {project}")
        return project
