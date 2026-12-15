from pathlib import Path
from app.core.hasher import calculate_file_hash


def scan_directory(directory):
    """
    Securely scan a directory and collect file paths and SHA-256 hashes.
    Symbolic links are skipped to prevent scanning outside the monitored folder.
    """

    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if directory.is_symlink():
        raise ValueError("Monitored directory cannot be a symbolic link.")

    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    directory = directory.resolve()

    file_data = {}

    for file_path in directory.rglob("*"):

        # Skip symbolic links
        if file_path.is_symlink():
            continue

        # Process regular files only
        if not file_path.is_file():
            continue

        resolved_path = file_path.resolve()

        # Ensure file stays inside monitored directory
        try:
            resolved_path.relative_to(directory)
        except ValueError:
            continue

        relative_path = str(file_path.relative_to(directory))

        file_data[relative_path] = {
            "hash": calculate_file_hash(resolved_path),
            "size": resolved_path.stat().st_size
        }

    return file_data
