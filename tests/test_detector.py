import json
from pathlib import Path

import pytest

from uni_builder.core.detector import detect_project


def test_flutter_detection(tmp_path):
    (tmp_path / "pubspec.yaml").write_text("name: example")
    result = detect_project(tmp_path)
    assert "Flutter" in result["technologies"]
    assert "Dart" in result["technologies"]


def test_react_native_detection(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({
        "dependencies": {"react-native": "^0.76"}
    }))
    result = detect_project(tmp_path)
    assert "React Native" in result["technologies"]


def test_capacitor_detection(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({
        "dependencies": {"@capacitor/core": "^6.0"}
    }))
    result = detect_project(tmp_path)
    assert "Capacitor" in result["technologies"]


def test_native_gradle_detection(tmp_path):
    app = tmp_path / "app" / "src" / "main"
    app.mkdir(parents=True)
    (tmp_path / "build.gradle").write_text("")
    (app / "AndroidManifest.xml").write_text(
        '<manifest package="com.example.test"/>'
    )
    result = detect_project(tmp_path)
    assert "Gradle" in result["technologies"]
    assert "Android Native" in result["technologies"]


def test_missing_project():
    with pytest.raises(ValueError):
        detect_project(Path("/uni-builder-nonexistent-project"))


def test_multiple_technologies(tmp_path):
    (tmp_path / "pubspec.yaml").write_text("name: example")
    (tmp_path / "MainActivity.kt").write_text("class MainActivity")
    result = detect_project(tmp_path)
    assert "Flutter" in result["technologies"]
    assert "Kotlin" in result["technologies"]
