import json
import os
from pathlib import Path

IGNORED = {
    ".git", ".gradle", ".idea", ".venv", "venv",
    "node_modules", "build", ".dart_tool",
    "__pycache__", "dist", ".pytest_cache"
}

def detect_project(root: Path) -> dict:
    root = root.expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Project directory not found: {root}")

    technologies = set()
    build_files = []
    package_data = {}

    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORED]
        current_path = Path(current)

        for filename in files:
            path = current_path / filename
            relative = str(path.relative_to(root))

            if filename in {
                "build.gradle", "build.gradle.kts",
                "settings.gradle", "settings.gradle.kts",
                "gradlew", "gradlew.bat",
                "pubspec.yaml", "Android.mk",
                "CMakeLists.txt", "config.xml",
                "ionic.config.json",
                "capacitor.config.ts",
                "capacitor.config.js",
                "capacitor.config.json",
                "package.json"
            }:
                build_files.append(relative)

            if filename.endswith(".kt"):
                technologies.add("Kotlin")
            elif filename.endswith(".java"):
                technologies.add("Java")
            elif filename.endswith(".groovy"):
                technologies.add("Groovy")
            elif filename.endswith(".dart"):
                technologies.add("Dart")
            elif filename.endswith((".cpp", ".c", ".h", ".hpp")):
                technologies.add("C/C++")

            if filename == "pubspec.yaml":
                technologies.add("Flutter")

            if filename == "Android.mk" or filename == "CMakeLists.txt":
                technologies.add("Android NDK")

            if filename == "package.json":
                try:
                    data = json.loads(path.read_text(errors="replace"))
                    deps = {}
                    deps.update(data.get("dependencies", {}))
                    deps.update(data.get("devDependencies", {}))
                    package_data.update(deps)

                    if "node" in str(data.get("engines", {})).lower():
                        technologies.add("Node.js")

                    if data.get("name"):
                        technologies.add("Node.js")

                except (OSError, ValueError):
                    pass

            if filename in {
                "build.gradle", "build.gradle.kts",
                "settings.gradle", "settings.gradle.kts"
            }:
                technologies.add("Gradle")

    deps = package_data

    if "react-native" in deps:
        technologies.add("React Native")

    if "expo" in deps:
        technologies.add("Expo")

    if any(x.startswith("@capacitor/") for x in deps):
        technologies.add("Capacitor")

    if any(x.startswith("@ionic/") for x in deps):
        technologies.add("Ionic")

    if any(x.startswith("cordova") or x == "cordova-android"
           for x in deps):
        technologies.add("Cordova")

    if (root / "capacitor.config.ts").exists() or \
       (root / "capacitor.config.js").exists() or \
       (root / "capacitor.config.json").exists():
        technologies.add("Capacitor")

    if (root / "ionic.config.json").exists():
        technologies.add("Ionic")

    if (root / "config.xml").exists() and "cordova" in str(deps).lower():
        technologies.add("Cordova")

    android_manifests = [
        p for p in root.rglob("AndroidManifest.xml")
        if not IGNORED.intersection(p.parts)
    ]

    has_gradle = "Gradle" in technologies

    if has_gradle and android_manifests:
        technologies.add("Android Native")

    if "React Native" in technologies:
        technologies.add("Node.js")

    if "Flutter" in technologies:
        technologies.add("Dart")

    if any(x in technologies for x in (
        "Capacitor", "Ionic", "Cordova", "React Native", "Expo"
    )):
        technologies.add("Node.js")

    priority = [
        "Flutter", "React Native", "Expo",
        "Capacitor", "Ionic", "Cordova",
        "Android Native", "Gradle"
    ]

    primary = next(
        (name for name in priority if name in technologies),
        next(iter(sorted(technologies)), None)
    )

    return {
        "project": str(root),
        "primary": primary or "Unknown",
        "technologies": sorted(technologies),
        "build_files": sorted(set(build_files)),
        "android_manifest_found": bool(android_manifests),
        "package_json_found": bool(package_data),
        "supported": bool(technologies)
    }
