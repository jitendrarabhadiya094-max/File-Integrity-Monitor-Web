import hashlib
import pytest

from app.core.hasher import calculate_file_hash


def test_calculate_file_hash(tmp_path):
    test_file = tmp_path / "test.txt"
    content = "GUJJU CYBERX"
    test_file.write_text(content)

    expected_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    result = calculate_file_hash(test_file)

    assert result == expected_hash


def test_calculate_file_hash_missing_file(tmp_path):
    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        calculate_file_hash(missing_file)
