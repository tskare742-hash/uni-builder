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
