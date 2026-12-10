# UNI-Builder

**Universal Android APK Builder**

Build Android APKs from multiple project technologies through one unified CLI.

## Supported Technologies
- Native Android (Java/Kotlin)
- Flutter
- React Native
- Expo
- Capacitor
- Ionic
- Cordova
- Gradle

## Installation
```bash
git clone https://github.com/tskare742-hash/uni-builder.git
cd uni-builder
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Usage
```bash
.venv/bin/uni-builder --help
.venv/bin/uni-builder scan /path/to/project
.venv/bin/uni-builder detect /path/to/project
```

## License
MIT
