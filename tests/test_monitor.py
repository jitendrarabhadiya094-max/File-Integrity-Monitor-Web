import pytest

from app.core.monitor import scan_directory


def test_scan_directory(tmp_path):
    test_file = tmp_path / "security_test.txt"
    test_file.write_text("GUJJU CYBERX")

    result = scan_directory(tmp_path)

    assert "security_test.txt" in result
    assert result["security_test.txt"]["size"] == 12
    assert len(result["security_test.txt"]["hash"]) == 64


def test_scan_empty_directory(tmp_path):
    result = scan_directory(tmp_path)

    assert result == {}


def test_scan_missing_directory(tmp_path):
    missing_directory = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        scan_directory(missing_directory)


def test_scan_file_instead_of_directory(tmp_path):
    test_file = tmp_path / "test.txt"
    test_file.write_text("Test")

    with pytest.raises(NotADirectoryError):
        scan_directory(test_file)


def test_scan_directory_skips_symlink(tmp_path):
    outside_file = tmp_path.parent / "outside_secret.txt"
    outside_file.write_text("External file")

    monitored_directory = tmp_path / "monitored"
    monitored_directory.mkdir()

    link = monitored_directory / "external_link.txt"
    link.symlink_to(outside_file)

    result = scan_directory(monitored_directory)

    assert "external_link.txt" not in result
