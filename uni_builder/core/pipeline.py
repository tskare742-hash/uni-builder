from pathlib import Path

from uni_builder.core.engine import build_project


def run_build(project, release=False):
    """Backward-compatible entry point for all build interfaces."""

    variant = "Release" if release else "Debug"

    result = build_project(
        Path(project),
        variant,
    )

    if not result["success"]:
        raise RuntimeError("Android build failed.")

    return Path(result["apk"])
