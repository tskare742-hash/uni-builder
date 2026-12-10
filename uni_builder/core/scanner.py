from pathlib import Path

MARKERS = {
    "Gradle": ["build.gradle", "build.gradle.kts"],
    "Flutter": ["pubspec.yaml"],
    "React Native": ["package.json"],
    "Capacitor": ["capacitor.config.ts", "capacitor.config.js"],
    "Cordova": ["config.xml"],
    "Ionic": ["ionic.config.json"],
    "Android Native": ["AndroidManifest.xml"],
    "Android NDK": ["CMakeLists.txt", "Android.mk"],
}

def scan_project(root: Path) -> dict:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"Project folder not found: {root}")

    technologies = set()
    files = []
    ignored = {".git", ".gradle", ".idea", "node_modules", "build", ".venv"}

    for path in root.rglob("*"):
        if not path.is_file() or ignored.intersection(path.parts):
            continue

        for tech, markers in MARKERS.items():
            if path.name in markers:
                technologies.add(tech)
                files.append(str(path.relative_to(root)))

        if path.suffix == ".kt":
            technologies.add("Kotlin")
        elif path.suffix == ".java":
            technologies.add("Java")
        elif path.suffix == ".groovy":
            technologies.add("Groovy")

    return {
        "root": str(root),
        "technologies": sorted(technologies),
        "build_files": sorted(set(files)),
    }
