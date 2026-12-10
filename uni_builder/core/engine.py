from pathlib import Path
import shutil

from uni_builder.adapters.registry import create_default_registry
from uni_builder.core.artifacts import export_apks

OUTPUT = Path.home() / "uni-builder" / "output"


def build_project(root: Path, variant="Debug"):
    root = Path(root).resolve()

    if not root.is_dir():
        raise RuntimeError(f"Project directory does not exist: {root}")

    registry = create_default_registry()
    adapter = registry.get_adapter(root)

    print(f"UNI-Builder adapter: {adapter.name}")

    result = adapter.build(root, variant)

    if not isinstance(result, dict):
        raise RuntimeError("Adapter returned an invalid build result.")

    result.setdefault("apks", [])

    if result.get("success"):
        exported, checks, report_path = export_apks(root, result["apks"])
        result["apks"] = exported
        result["verification"] = checks
        result["report"] = str(report_path)

        if result["apks"] and not any(x["valid"] for x in checks):
            result["success"] = False
            result["error"] = "No valid APK artifacts were produced."

    return result
