# FileWatch: Hashing Files in Python

A Python file integrity script that computes cryptographic hashes for files in 4096-byte binary chunks (`rb`), handles missing or unreadable files gracefully, and demonstrates how even a single-character change alters the resulting hash.

## Legal & Ethical Notice

Scanning, monitoring, or attacking systems or directories you do not own or do not have explicit written permission to test is illegal and unethical. This project and script are intended strictly for educational purposes and only monitor your own local test folder (`test_folder`).

## Core Requirements

* **Level:** Beginner
* **Estimated Time:** 2–3 hours
* **Binary Chunked Hashing (`hash_file`):** Reads files in binary mode (`"rb"`) in `4096`-byte chunks and computes the hash without loading entire files into memory at once.
* **Test Folder Workflow:** Scans files inside `test_folder`, prints each file's hash, shows identical hashes when re-running on unchanged files, and detects hash changes when even one character in a file is modified.
* **Resilient Error Handling:** Catches missing files, unreadable files, and I/O errors (`FileNotFoundError`, `OSError`) without crashing the script.
* **Verification with System Tools:** Output hashes can be cross-checked against built-in tools such as `certutil -hashfile <file> SHA256` on Windows or `sha256sum <file>` on Linux.

## Optional Feature (Stretch Goal)

* **Algorithm Selection (`SHA-256` and `SHA-1`):** Supports selecting either `SHA-256` or `SHA-1` via the `--hash_method` command-line argument or interactively from the terminal prompt (`1` for `SHA-256`, `2` for `SHA-1`).
* **Why `SHA-256` Is Preferred Over `SHA-1`:** `SHA-1` is cryptographically weakened and vulnerable to practical collision attacks (where two different inputs produce the same hash), making it unsuitable for modern integrity or security guarantees. `SHA-256` produces a 256-bit digest with substantially stronger collision resistance.

## Additional Custom Enhancements

Beyond the core and optional requirements, the following features were added to support historical tracking and clearer inspection:

* **Persistent JSON History Log:** Loads prior scan history and appends each scan run to `Changes_in_Hash_Values.json` (stored under `Hash_Values_Saved_Changes/`), allowing comparisons against earlier records.
* **Algorithm-Scoped Status Detection:** Classifies each scanned file as `NEW FILE`, `UNCHANGED`, or `CHANGED` by matching against the latest recorded entry for both the file path and the selected hash algorithm (`SHA-256` or `SHA-1`), and displays the previous hash when changed.
* **Extra Metadata & Short Hash ID:** Extracts and records each file's last modified timestamp (`Last Modified`), full/absolute path, and a 12-character `Hash ID` prefix alongside the full digest.
* **Automatic Target Folder Creation:** Creates `BASE_DIR` (`test_folder`) if it does not exist yet and prints instructions to add files before re-running.
