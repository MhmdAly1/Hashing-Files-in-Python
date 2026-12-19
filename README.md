# FileWatch: File Integrity Monitor in Python

A progressive Python File Integrity Monitoring (FIM) project built over weekly milestones. It computes cryptographic hashes for files in 4096-byte binary chunks (`rb`), stores a JSON baseline snapshot, compares future scans using Python sets to detect **added**, **modified**, and **deleted** files, and includes automated `pytest` tests.

## Legal & Ethical Notice

Scanning, monitoring, or attacking systems or directories you do not own or do not have explicit written permission to test is illegal and unethical. This project and script are intended strictly for educational purposes and only monitor your own local test folder (`test_folder`).

---

## Week 1: Hashing Files in Python

A foundational script that computes cryptographic hashes for files in 4096-byte binary chunks (`rb`), handles missing or unreadable files gracefully, and demonstrates how even a single-character change alters the resulting hash.

### Core Requirements (Week 1)
- **Level:** Beginner
- **Estimated Time:** 2–3 hours
- **Binary Chunked Hashing (`hash_file`):** Reads files in binary mode (`"rb"`) in `4096`-byte chunks and computes the hash without loading entire files into memory at once.
- **Test Folder Workflow:** Scans files inside `test_folder`, prints each file's hash, shows identical hashes when re-running on unchanged files, and detects hash changes when even one character in a file is modified.
- **Resilient Error Handling:** Catches missing files, unreadable files, and I/O errors (`FileNotFoundError`, `OSError`) without crashing the script.
- **Verification with System Tools:** Output hashes can be cross-checked against built-in tools such as `certutil -hashfile <file> SHA256` on Windows or `sha256sum <file>` on Linux.

### Optional Feature (Stretch Goal)
- **Algorithm Selection (`SHA-256` and `SHA-1`):** Supports selecting either `SHA-256` or `SHA-1` via the `--hash_method` command-line argument or interactively from the terminal prompt (`1` for `SHA-256`, `2` for `SHA-1`).
- **Why `SHA-256` Is Preferred Over `SHA-1`:** `SHA-1` is cryptographically weakened and vulnerable to practical collision attacks (where two different inputs produce the same hash), making it unsuitable for modern integrity or security guarantees. `SHA-256` produces a 256-bit digest with substantially stronger collision resistance.

### Additional Custom Enhancements (Week 1)
- **Persistent JSON History Log:** Loaded prior scan history and appended each scan run to `Changes_in_Hash_Values.json` (stored under `Hash_Values_Saved_Changes/`), allowing comparisons against earlier records.
- **Algorithm-Scoped Status Detection:** Classified each scanned file as `NEW FILE`, `UNCHANGED`, or `CHANGED` by matching against the latest recorded entry for both the file path and the selected hash algorithm (`SHA-256` or `SHA-1`), displaying the previous hash when changed.
- **Extra Metadata & Short Hash ID:** Extracted and recorded each file's last modified timestamp (`Last Modified`), full/absolute path, and a 12-character `Hash ID` prefix alongside the full digest.
- **Automatic Target Folder Creation:** Creates `BASE_DIR` (`test_folder`) if it does not exist yet and prints instructions to add files before re-running.

---

## Week 2: Baseline Snapshots, Comparison & Testing

Refactored the tool from a historical log into a structured baseline-based File Integrity Monitor with recursive scanning, set-based comparison, CLI subcommands, and automated unit tests.

### Core Requirements (Week 2)
- **Level:** Beginner+
- **Recursive Directory Scanning (`build_snapshot`):** Walks the target directory and all subdirectories using `Path.rglob("*")`, computes file hashes via `hash_file`, stores relative POSIX paths (`relative_to(...).as_posix()`), and excludes the `baseline.json` file from the snapshot.
- **JSON Baseline Storage (`save_baseline` / `load_baseline`):** Saves the snapshot dictionary (`{relative_path: hash}`) to `baseline.json` with automatic parent directory creation, and safely loads it back—returning an empty dictionary `{}` if the file is missing, empty, or corrupt.
- **Set-Based Comparison (`compare_snapshots`):** Compares baseline and current snapshot keys using Python `set` operations (`-` for added/deleted, `&` for common files) to identify and return sorted lists of **Added**, **Modified**, and **Deleted** files.
- **Structured Integrity Report (`print_report`):** Prints a clear, categorized report showing added (`+`), modified (`~`), and deleted (`-`) files, or `"No changes detected."` when both snapshots match.
- **Automated Testing (`pytest`):** Includes unit tests in `test_fim.py` using pytest's `tmp_path` fixture covering recursive scanning, baseline exclusion, save/load round-trips, unchanged snapshots, added/modified/deleted detection, and missing/corrupt baseline handling.

### Usage

#### 1. Command-Line Mode (CLI)
Use `argparse` subcommands to create a baseline or check for changes:

```bash
# Create and save a baseline snapshot
python fim.py baseline

# Compare current directory against the saved baseline
python fim.py check

# Optional arguments
python fim.py baseline --dir /path/to/folder --baseline_file /path/to/baseline.json --hash_method SHA-256
python fim.py check --dir /path/to/folder --baseline_file /path/to/baseline.json --hash_method SHA-1
```
#### 2. Interactive Mode (IDE / No Arguments)
If executed directly from an IDE (e.g., VS Code) without CLI arguments, the script automatically prompts you to select the action:
Select command: Type 1 for 'baseline', Type 2 for 'check'

### Running Tests
Install pytest if needed, then run:
pytest -v
The test suite (test_fim.py) verifies:

test_build_snapshot_includes_subfolders_and_excludes_baseline

test_save_and_load_baseline

test_compare_no_changes

test_compare_detects_added_modified_deleted

test_load_baseline_missing_or_corrupt
