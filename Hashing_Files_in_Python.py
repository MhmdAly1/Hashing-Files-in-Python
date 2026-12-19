import argparse
import hashlib
import json
from pathlib import Path
from typing import Optional


DEFAULT_BASE_DIR = Path(r'E:\Skill_Me_Internship\test_folder')
DEFAULT_BASELINE_FILE = DEFAULT_BASE_DIR.parent / 'baseline.json'
CHUNK_SIZE = 4096


def hash_file(path: Path, hash_method: str, chunk_size: int = CHUNK_SIZE) -> Optional[str]:
    method = hash_method.upper()
    if method == "SHA-1":
        digest = hashlib.sha1()
    elif method == "SHA-256":
        digest = hashlib.sha256()
    else:
        print(f"[ERROR] Unsupported hash method: {hash_method}")
        return None

    try:
        with open(path, "rb") as file_obj:
            while chunk := file_obj.read(chunk_size):
                digest.update(chunk)
        return digest.hexdigest()
    except FileNotFoundError:
        print(f"[ERROR] File not found: {path}")
        return None
    except OSError as exc:
        print(f"[ERROR] Could not read file '{path}': {exc}")
        return None


def build_snapshot(folder: Path, hash_method: str = "SHA-256", exclude_file: Optional[Path] = None) -> dict[str, str]:
    snapshot: dict[str, str] = {}
    excluded_resolved = exclude_file.resolve() if exclude_file is not None else None

    for entry in folder.rglob("*"):
        if not entry.is_file():
            continue
        if excluded_resolved is not None and entry.resolve() == excluded_resolved:
            continue

        hash_value = hash_file(entry, hash_method)
        if hash_value is None:
            continue

        rel_path = entry.relative_to(folder).as_posix()
        snapshot[rel_path] = hash_value

    return snapshot


def save_baseline(snapshot: dict[str, str], baseline_path: Path) -> None:
    baseline_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(baseline_path, 'w', encoding="utf-8") as save_file:
            json.dump(snapshot, save_file, indent=4)
        print(f"Baseline saved to '{baseline_path}' ({len(snapshot)} files).")
    except (OSError, TypeError) as exc:
        print(f"[ERROR] Could not save baseline '{baseline_path}': {exc}")


def load_baseline(baseline_path: Path) -> dict[str, str]:
    if not baseline_path.exists() or baseline_path.stat().st_size == 0:
        return {}
    try:
        with open(baseline_path, 'r', encoding="utf-8") as read_baseline:
            old_baseline = json.load(read_baseline)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"[WARNING] Could not read baseline file '{baseline_path}': {exc}")
        return {}
    if isinstance(old_baseline, dict):
        return old_baseline
    return {}


def compare_snapshots(baseline: dict[str, str], current: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    base_keys = set(baseline.keys())
    curr_keys = set(current.keys())

    added = curr_keys - base_keys
    deleted = base_keys - curr_keys
    common = base_keys & curr_keys

    modified = []
    for path in common:
        if baseline[path] != current[path]:
            modified.append(path)

    return sorted(added), sorted(modified), sorted(deleted)


def print_report(added: list[str], modified: list[str], deleted: list[str]) -> None:
    if not added and not modified and not deleted:
        print("No changes detected.")
        return

    print("=== File Integrity Report ===")

    print("\nAdded:")
    if added:
        for path in added:
            print(f"  + {path}")
    else:
        print("  (none)")

    print("\nModified:")
    if modified:
        for path in modified:
            print(f"  ~ {path}")
    else:
        print("  (none)")

    print("\nDeleted:")
    if deleted:
        for path in deleted:
            print(f"  - {path}")
    else:
        print("  (none)")


def main() -> None:
    parser = argparse.ArgumentParser(description="File Integrity Monitor (Week 2)")
    parser.add_argument("--hash_method", default="SHA-256", help="Select hash function: SHA-256, SHA-1")
    parser.add_argument("--dir", type=Path, default=DEFAULT_BASE_DIR, help="Target folder path")
    parser.add_argument("--baseline_file", type=Path, default=DEFAULT_BASELINE_FILE, help="Path to baseline.json")

    subparsers = parser.add_subparsers(dest="command", required=False)
    subparsers.add_parser("baseline", help="Create and save a baseline snapshot")
    subparsers.add_parser("check", help="Compare current folder against saved baseline")

    args = parser.parse_args()

    command = args.command
    if command is None:
        print("Select command: Type 1 for 'baseline', Type 2 for 'check'")
        try:
            choice = input().strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[INFO] Input cancelled.")
            return

        if choice == "1":
            command = "baseline"
        elif choice == "2":
            command = "check"
        else:
            print("[ERROR] Invalid choice. Please type 1 for baseline or 2 for check.")
            return

    base_dir: Path = args.dir
    baseline_file: Path = args.baseline_file
    hash_method = str(args.hash_method).strip().upper()

    if hash_method not in ("SHA-1", "SHA-256"):
        print(f"[ERROR] Unsupported hash method: {args.hash_method}")
        return

    if not base_dir.exists() or not base_dir.is_dir():
        try:
            base_dir.mkdir(parents=True, exist_ok=False)
        except OSError as exc:
            print(f"[ERROR] Failed to create directory '{base_dir}': {exc}")
            return
        print(
            f"[ERROR] The path did not exist, so the program created it.\n"
            f"        Add files inside the directory: {base_dir}\n"
            f"        Re-run the program to continue."
        )
        return

    if command == "baseline":
        snapshot = build_snapshot(base_dir, hash_method, baseline_file)
        save_baseline(snapshot, baseline_file)

    elif command == "check":
        if not baseline_file.exists():
            print(f"[ERROR] Baseline file not found: '{baseline_file}'. Run the 'baseline' command first.")
            return

        old_baseline = load_baseline(baseline_file)
        current_snapshot = build_snapshot(base_dir, hash_method, baseline_file)
        added, modified, deleted = compare_snapshots(old_baseline, current_snapshot)
        print_report(added, modified, deleted)


if __name__ == "__main__":
    main()
