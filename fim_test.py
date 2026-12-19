from pathlib import Path
from Hashing_Files_in_Python import (
    build_snapshot,
    save_baseline,
    load_baseline,
    compare_snapshots,
)


def test_build_snapshot_includes_subfolders_and_excludes_baseline(tmp_path: Path):
    """Ensure subfolders are scanned, relative paths are used, and baseline file is excluded."""
    sub = tmp_path / "subfolder"
    sub.mkdir()

    (tmp_path / "root.txt").write_text("hello", encoding="utf-8")
    (sub / "nested.txt").write_text("world", encoding="utf-8")
    baseline_file = tmp_path / "baseline.json"
    baseline_file.write_text("{}", encoding="utf-8")

    snapshot = build_snapshot(tmp_path, "SHA-256", exclude_file=baseline_file)

    assert "root.txt" in snapshot
    assert "subfolder/nested.txt" in snapshot
    assert "baseline.json" not in snapshot
    assert len(snapshot) == 2


def test_save_and_load_baseline(tmp_path: Path):
    """Ensure the snapshot dictionary is saved to JSON and loaded back identically."""
    baseline_file = tmp_path / "data" / "baseline.json"
    original = {
        "a.txt": "hash_aaa",
        "sub/b.txt": "hash_bbb",
    }

    save_baseline(original, baseline_file)
    loaded = load_baseline(baseline_file)

    assert baseline_file.exists()
    assert loaded == original


def test_compare_no_changes(tmp_path: Path):
    """Ensure no changes are reported when both snapshots match."""
    (tmp_path / "file1.txt").write_text("unchanged", encoding="utf-8")

    baseline = build_snapshot(tmp_path, "SHA-256")
    current = build_snapshot(tmp_path, "SHA-256")

    added, modified, deleted = compare_snapshots(baseline, current)

    assert added == []
    assert modified == []
    assert deleted == []


def test_compare_detects_added_modified_deleted(tmp_path: Path):
    """Ensure added, modified, and deleted files are accurately detected."""
    file_keep = tmp_path / "keep.txt"
    file_mod = tmp_path / "modify.txt"
    file_del = tmp_path / "delete.txt"

    file_keep.write_text("same", encoding="utf-8")
    file_mod.write_text("old content", encoding="utf-8")
    file_del.write_text("bye", encoding="utf-8")

    baseline = build_snapshot(tmp_path, "SHA-256")

    # Apply the three changes
    file_mod.write_text("new content", encoding="utf-8")
    file_del.unlink()
    (tmp_path / "added.txt").write_text("hello new", encoding="utf-8")

    current = build_snapshot(tmp_path, "SHA-256")
    added, modified, deleted = compare_snapshots(baseline, current)

    assert added == ["added.txt"]
    assert modified == ["modify.txt"]
    assert deleted == ["delete.txt"]


def test_load_baseline_missing_or_corrupt(tmp_path: Path):
    """Ensure an empty dict is safely returned if the baseline file is missing or corrupt."""
    missing_file = tmp_path / "does_not_exist.json"
    assert load_baseline(missing_file) == {}

    corrupt_file = tmp_path / "corrupt.json"
    corrupt_file.write_text("{not valid json", encoding="utf-8")
    assert load_baseline(corrupt_file) == {}