def detect_changes(previous_scan, current_scan):
    """
    Compare two directory scans and detect file changes.
    """

    changes = []

    previous_files = set(previous_scan.keys())
    current_files = set(current_scan.keys())

    # Detect new files
    for file_path in current_files - previous_files:
        changes.append({
            "file": file_path,
            "status": "NEW"
        })

    # Detect deleted files
    for file_path in previous_files - current_files:
        changes.append({
            "file": file_path,
            "status": "DELETED"
        })

    # Detect modified and unchanged files
    for file_path in previous_files & current_files:
        old_hash = previous_scan[file_path]["hash"]
        new_hash = current_scan[file_path]["hash"]

        if old_hash != new_hash:
            status = "MODIFIED"
        else:
            status = "UNCHANGED"

        changes.append({
            "file": file_path,
            "status": status
        })

    return sorted(changes, key=lambda item: item["file"])
