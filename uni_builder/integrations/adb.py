import subprocess


class ADBManager:

    def __init__(self):
        self.adb = "adb"

    def run(self, *args):
        return subprocess.run(
            [self.adb, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
            shell=False
        )

    def devices(self):
        result = self.run("devices")

        if result.returncode != 0:
            raise RuntimeError(result.stderr)

        return [
            line.split()[0]
            for line in result.stdout.splitlines()[1:]
            if len(line.split()) >= 2
            and line.split()[1] == "device"
        ]

    def install(self, apk, device):
        result = self.run(
            "-s", device, "install", "-r", str(apk)
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr)
        return result.stdout

    def push(self, apk, device):
        result = self.run(
            "-s", device,
            "push", str(apk),
            "/sdcard/Download/" + apk.name
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr)
        return result.stdout
