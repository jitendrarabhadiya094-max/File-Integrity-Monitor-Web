import hashlib
from pathlib import Path


def calculate_file_hash(file_path):
    """
    Calculate SHA-256 hash of a file.
    Reads the file in chunks to support large files.
    """

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()
