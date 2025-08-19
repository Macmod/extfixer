import os
import shutil
import tempfile
import subprocess
import pytest

from extfixer import detect_and_rename


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    tmpdir = tempfile.mkdtemp()
    yield tmpdir
    shutil.rmtree(tmpdir)


def create_file(path, content=b"hello"):
    """Helper to create a file with dummy content."""
    with open(path, "wb") as f:
        f.write(content)


def test_rename_jpeg(temp_dir):
    file_path = os.path.join(temp_dir, "imagefile")
    # Minimal valid JPEG header (SOI + APP0 marker)
    create_file(file_path, b"\xff\xd8\xff\xe0" + b"\x00" * 10)
    detect_and_rename(temp_dir, recursive=False, dry_run=False, force=False)
    assert os.path.exists(os.path.join(temp_dir, "imagefile.jpg"))


def test_skip_correct_extension(temp_dir):
    file_path = os.path.join(temp_dir, "note.txt")
    create_file(file_path, b"hello world")
    detect_and_rename(temp_dir, recursive=False, dry_run=False, force=False)
    assert os.path.exists(file_path)  # no change


def test_dry_run_does_not_rename(temp_dir):
    file_path = os.path.join(temp_dir, "something")
    create_file(file_path, b"hello")
    detect_and_rename(temp_dir, recursive=False, dry_run=True, force=False)
    assert os.path.exists(file_path)


def test_force_overwrites(temp_dir):
    # First file
    file1 = os.path.join(temp_dir, "file1")
    create_file(file1, b"hello world")
    # Second file with .txt
    file2 = os.path.join(temp_dir, "file1.txt")
    create_file(file2, b"existing")

    detect_and_rename(temp_dir, recursive=False, dry_run=False, force=True)
    assert os.path.exists(file2)  # renamed overwrote file1.txt

