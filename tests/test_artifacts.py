import zipfile

from uni_builder.core.artifacts import verify_apk


def test_valid_apk_archive(tmp_path):
    apk = tmp_path / "test.apk"

    with zipfile.ZipFile(apk, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"manifest")
        archive.writestr("classes.dex", b"classes")

    result = verify_apk(apk)

    assert result["valid"] is True
    assert result["size"] > 0


def test_invalid_apk(tmp_path):
    apk = tmp_path / "broken.apk"
    apk.write_text("not an apk")

    result = verify_apk(apk)

    assert result["valid"] is False


def test_missing_apk(tmp_path):
    result = verify_apk(tmp_path / "missing.apk")

    assert result["valid"] is False
