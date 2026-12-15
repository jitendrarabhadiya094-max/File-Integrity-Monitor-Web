from app.core.detector import detect_changes


def test_detect_new_file():
    previous_scan = {}

    current_scan = {
        "new.txt": {"hash": "abc123"}
    }

    result = detect_changes(previous_scan, current_scan)

    assert result == [
        {"file": "new.txt", "status": "NEW"}
    ]


def test_detect_deleted_file():
    previous_scan = {
        "old.txt": {"hash": "abc123"}
    }

    current_scan = {}

    result = detect_changes(previous_scan, current_scan)

    assert result == [
        {"file": "old.txt", "status": "DELETED"}
    ]


def test_detect_modified_file():
    previous_scan = {
        "test.txt": {"hash": "old_hash"}
    }

    current_scan = {
        "test.txt": {"hash": "new_hash"}
    }

    result = detect_changes(previous_scan, current_scan)

    assert result == [
        {"file": "test.txt", "status": "MODIFIED"}
    ]


def test_detect_unchanged_file():
    previous_scan = {
        "test.txt": {"hash": "same_hash"}
    }

    current_scan = {
        "test.txt": {"hash": "same_hash"}
    }

    result = detect_changes(previous_scan, current_scan)

    assert result == [
        {"file": "test.txt", "status": "UNCHANGED"}
    ]


def test_detect_multiple_changes():
    previous_scan = {
        "old.txt": {"hash": "hash1"},
        "modified.txt": {"hash": "old_hash"},
        "same.txt": {"hash": "same_hash"}
    }

    current_scan = {
        "new.txt": {"hash": "hash2"},
        "modified.txt": {"hash": "new_hash"},
        "same.txt": {"hash": "same_hash"}
    }

    result = detect_changes(previous_scan, current_scan)

    assert result == [
        {"file": "modified.txt", "status": "MODIFIED"},
        {"file": "new.txt", "status": "NEW"},
        {"file": "old.txt", "status": "DELETED"},
        {"file": "same.txt", "status": "UNCHANGED"}
    ]


def test_detect_no_changes():
    previous_scan = {}

    current_scan = {}

    result = detect_changes(previous_scan, current_scan)

    assert result == []
