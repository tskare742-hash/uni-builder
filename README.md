# UNI-Builder

Universal Android APK Builder. Detect, build, verify and manage Android APKs from multiple project technologies.

## Supported technologies
- Native Android / Gradle (Java and Kotlin)
- Flutter
- React Native
- Expo
- Capacitor
- Ionic
- Cordova

## Requirements
- Python 3.11+
- Java JDK 17 or newer
- Android SDK and build tools
- Technology-specific SDKs for your project

## Installation

```bash
git clone https://github.com/tskare742-hash/uni-builder.git
cd uni-builder
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

Optional integrations:

```bash
.venv/bin/pip install -e ".[mcp,desktop]"
```

## CLI usage

```bash
uni-builder --help
uni-builder doctor
uni-builder scan ./my-project
uni-builder detect ./my-project
uni-builder build ./my-project
uni-builder build ./my-project --release
uni-builder verify ./my-project/dist/apk/app.apk
uni-builder report ./my-project
uni-builder devices
uni-builder install-apk app.apk DEVICE_ID
uni-builder push-apk app.apk DEVICE_ID
```

## Build output

Generated APKs are stored under `PROJECT/dist/apk/`. Build metadata is written to `PROJECT/dist/build-report.json`.

## MCP server

Install the MCP extra and run `uni-builder-mcp`. The server exposes project detection, APK building, device management, APK installation, transfer and build-report tools over stdio.

## Desktop GUI

Install the desktop extra and run `uni-builder-gui`.

## Docker

Use `docker compose -f docker/compose.yml build` and configure Android SDK access before building projects.

## Development

```bash
pytest -q
ruff check uni_builder tests
python -m build
```

## License
MIT


# UNI-Builder Usage Guide

## Installation

```bash
git clone https://github.com/tskare742-hash/uni-builder.git
cd uni-builder
python -m venv .venv
source .venv/bin/activate
pip install .
```

## Launch GUI

```bash
uni-builder-gui
```

## CLI Commands

```bash
uni-builder doctor
uni-builder detect /path/to/project
uni-builder scan /path/to/project
uni-builder build /path/to/project
uni-builder build /path/to/project --release
uni-builder verify /path/to/application.apk
uni-builder report /path/to/project
uni-builder devices
```

## Building an APK

1. Open UNI-Builder GUI.
2. Select your Android project folder.
3. Click Detect Project.
4. Choose Debug or Release.
5. Click Build APK.
6. Find your APK in `dist/apk/`.

## Supported Technologies

- Native Android (Java/Kotlin)
- Flutter
- React Native
- Expo
- Ionic
- Capacitor
- Cordova
- Gradle

## Requirements

- Python 3.10+
- Java JDK 17
- Android SDK and ADB
- Relevant framework SDK for your project.

## Troubleshooting

Run `uni-builder doctor` to identify missing dependencies.

GitHub: https://github.com/tskare742-hash/uni-builder
