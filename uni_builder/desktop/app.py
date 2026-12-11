import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from uni_builder.core.detector import detect_project
from uni_builder.core.pipeline import run_build


class BuildWorker(QThread):
    finished_result = Signal(str)

    def __init__(self, project, release):
        super().__init__()
        self.project = project
        self.release = release

    def run(self):
        try:
            apk = run_build(self.project, self.release)
            self.finished_result.emit(f"BUILD SUCCESS\nAPK: {apk}")
        except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
            self.finished_result.emit(f"BUILD FAILED\n{exc}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UNI-Builder - Android APK Builder")
        self.resize(850, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(QLabel("UNI-Builder Universal Android APK Builder"))

        row = QHBoxLayout()
        self.project = QLineEdit()
        self.project.setPlaceholderText("Select Android project directory")
        browse = QPushButton("Browse")
        browse.clicked.connect(self.browse)
        row.addWidget(self.project)
        row.addWidget(browse)
        layout.addLayout(row)

        self.release = QCheckBox("Release build")
        layout.addWidget(self.release)

        buttons = QHBoxLayout()
        detect = QPushButton("Detect Project")
        detect.clicked.connect(self.detect)
        build = QPushButton("Build APK")
        build.clicked.connect(self.build)
        buttons.addWidget(detect)
        buttons.addWidget(build)
        layout.addLayout(buttons)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

    def browse(self):
        path = QFileDialog.getExistingDirectory(self, "Select Project")
        if path:
            self.project.setText(path)

    def detect(self):
        try:
            info = detect_project(Path(self.project.text()).expanduser())
            self.output.setPlainText(str(info))
        except (ValueError, OSError) as exc:
            self.output.setPlainText(f"Detection failed: {exc}")

    def build(self):
        project = self.project.text().strip()
        if not project:
            self.output.setPlainText("Select a project first.")
            return

        self.output.setPlainText("Building APK. Please wait...")
        self.worker = BuildWorker(project, self.release.isChecked())
        self.worker.finished_result.connect(self.output.setPlainText)
        self.worker.start()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
