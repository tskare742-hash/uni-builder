from unittest.mock import patch

from uni_builder.adapters.flutter import FlutterAdapter
from uni_builder.adapters.gradle import GradleAdapter
from uni_builder.adapters.react_native import ReactNativeAdapter
from uni_builder.adapters.web_wrapper import WebWrapperAdapter


def test_flutter_detection(tmp_path):
    (tmp_path / "pubspec.yaml").write_text(
        "name: test_app\ndependencies:\n  flutter:\n    sdk: flutter\n"
    )

    assert FlutterAdapter().detect(tmp_path)


def test_gradle_detection(tmp_path):
    (tmp_path / "build.gradle").write_text(
        "rootProject.name = 'test'\n"
    )

    assert GradleAdapter().detect(tmp_path)


def test_react_native_detection(tmp_path):
    (tmp_path / "package.json").write_text(
        '{"dependencies":{"react-native":"0.76.0"}}'
    )

    assert ReactNativeAdapter().detect(tmp_path)


def test_expo_detection(tmp_path):
    (tmp_path / "package.json").write_text(
        '{"dependencies":{"expo":"52.0.0"}}'
    )

    adapter = ReactNativeAdapter()

    assert adapter.detect(tmp_path)
    assert adapter.inspect(tmp_path)["framework"] == "Expo"


def test_capacitor_detection(tmp_path):
    (tmp_path / "package.json").write_text(
        '{"dependencies":{"@capacitor/core":"6.0.0"}}'
    )

    assert WebWrapperAdapter().detect(tmp_path)


def test_ionic_detection(tmp_path):
    (tmp_path / "ionic.config.json").write_text("{}")

    assert WebWrapperAdapter().detect(tmp_path)


@patch("uni_builder.adapters.gradle.subprocess.run")
def test_gradle_build_command(mock_run, tmp_path):
    (tmp_path / "gradlew").write_text("#!/bin/sh\n")

    GradleAdapter().build(tmp_path, "Debug")

    assert mock_run.called


