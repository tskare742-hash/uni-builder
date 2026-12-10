from pathlib import Path
from apkbuilder.adapters.flutter.adapter import FlutterAdapter
from apkbuilder.adapters.react_native.adapter import ReactNativeAdapter
from apkbuilder.adapters.capacitor.adapter import CapacitorAdapter
from apkbuilder.adapters.ionic.adapter import IonicAdapter
from apkbuilder.adapters.cordova.adapter import CordovaAdapter

class UniBuildEngine:
    def __init__(self, project_dir):
        self.project_dir = Path(project_dir).resolve()
        self.adapters = {
            "flutter": FlutterAdapter(),
            "react_native": ReactNativeAdapter(),
            "capacitor": CapacitorAdapter(),
            "ionic": IonicAdapter(),
            "cordova": CordovaAdapter()
        }

    def detect(self):
        checks = {
            "flutter": ["pubspec.yaml"],
            "react_native": ["package.json", "android"],
            "capacitor": ["capacitor.config.ts", "capacitor.config.json"],
            "ionic": ["ionic.config.json"],
            "cordova": ["config.xml"]
        }
        found = []
        for name, files in checks.items():
            if all((self.project_dir / f).exists() for f in files):
                found.append(name)
        return found

    def build(self, technology=None):
        targets = [technology] if technology else self.detect()
        results = {}
        for target in targets:
            adapter = self.adapters.get(target)
            if adapter is None:
                results[target] = {"status": "unsupported"}
                continue
            try:
                results[target] = adapter.build(self.project_dir)
            except Exception as exc:
                results[target] = {"status": "error", "error": str(exc)}
        return results
