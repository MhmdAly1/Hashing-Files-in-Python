import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


parser = argparse.ArgumentParser()
parser.add_argument("--hash_method", help="Select The Hash Function: SHA-256, SHA-1")
args = parser.parse_args()

BASE_DIR = Path(r'E:\Skill_Me_Internship\test_folder')
LOG_FILE = Path(r'E:\Skill_Me_Internship\test_folder\Hash_Values_Saved_Changes\Changes_in_Hash_Values.json')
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


def load_all_old_history(log_path: Path) -> list[list[dict]]:
    if not log_path.exists() or log_path.stat().st_size == 0:
        return []

    try:
        with open(log_path, 'r', encoding="utf-8") as readSaveFile:
            data = json.load(readSaveFile)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"[WARNING] Could not read history file '{log_path}': {exc}")
        return []

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [[data]]
    return []


def get_latest_record(history: list[list[dict]], file_path_str: str, hash_method: str,) -> Optional[dict]:
    for group in reversed(history):
        for item in group:
            if (item.get("File Full Path") == file_path_str and 
                str(item.get("Hash Function", "")).upper() == hash_method.upper()
            ):
                return item
    return None


def main() -> None:
    if not BASE_DIR.exists() or not BASE_DIR.is_dir():
        try:
            BASE_DIR.mkdir(parents=True, exist_ok=False)
        except OSError as exc:
            print(f"[ERROR] Failed to create directory '{BASE_DIR}': {exc}")
            return
        print(
            f"[ERROR] The Path Was Not Exists, So The Program Created it.\n"
            f"        Add Files Inside The Directory : {BASE_DIR}\n"
            f"        Re-Run The Program To Calculate The Hashes."
        )
        return

    if args.hash_method is not None:
        normalized = str(args.hash_method).strip().upper()
        if normalized in ("SHA-1", "SHA-256"):
            args.hash_method = normalized
        else:
            print(f"[ERROR] Unsupported hash method: {args.hash_method}")
            return
    else:
        print("Choose Hash Function: Type 1 For SHA-256, Type 2 For SHA-1")
        try:
            hash_method = input().strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[INFO] Input cancelled.")
            return

        if hash_method == "1":
            args.hash_method = "SHA-256"
        elif hash_method == "2":
            args.hash_method = "SHA-1"
        else:
            print("[ERROR] Invalid choice. Please type 1 for SHA-256 or 2 for SHA-1.")
            return

    old_data = load_all_old_history(LOG_FILE)
    current_group = []
    print(f"These Hashes Are Extracted Using {args.hash_method}\n")

    for entry in BASE_DIR.iterdir():
        if not entry.is_file():
            continue

        current_hash = hash_file(entry, args.hash_method, CHUNK_SIZE)
        if current_hash is None:
            continue

        full_path_str = str(entry.resolve())
        last_record = get_latest_record(old_data, full_path_str, args.hash_method)
        if last_record is None:
            status = "NEW FILE"
        elif last_record.get("Hash Value") == current_hash:
            status = "UNCHANGED"
        else:
            status = "CHANGED"

        Hash_ID = current_hash[:12]

        try:
            last_modified = str(datetime.fromtimestamp(entry.stat().st_mtime))
        except OSError as exc:
            print(f"[WARNING] Could not read metadata for '{entry}': {exc}")
            last_modified = "Unknown"

        print(
            f"Status         : {status}\n"
            f"Hash Function  : {args.hash_method}\n"
            f"Hash ID        : {Hash_ID}\n"
            f"File Name is   : {entry.name}\n"
            f"File Full Path : {entry.absolute()}\n"
            f"Last Modified  : {last_modified}\n"
            f"Hash Value     : {current_hash}"
        )
        if status == "CHANGED" and last_record is not None:
            print(f"Previous Hash  : {last_record.get('Hash Value')}")
        print()

        current_group.append(
            {
                "Hash Function": args.hash_method,
                "Hash ID": Hash_ID,
                "File Name": entry.name,
                "File Full Path": full_path_str,
                "Last Modified": last_modified,
                "Hash Value": current_hash,
            }
        )

    if current_group:
        old_data.append(current_group)
        try:
            LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(LOG_FILE, 'w', encoding="utf-8") as save_file:
                json.dump(old_data, save_file, indent=4)
            print("Saved as JSON !")
        except (OSError, TypeError) as exc:
            print(f"[ERROR] Could not save JSON log '{LOG_FILE}': {exc}")


if __name__ == "__main__":
    main()