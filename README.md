# FileWatch: Hashing Files in Python

A beginner Python script that computes SHA-256 hashes for files in chunks to verify file integrity and demonstrate the avalanche effect when even a single character changes.

## Legal & Ethical Notice

Scanning, monitoring, or attacking systems or directories you do not own or do not have explicit written permission to test is illegal and unethical. This project and script are intended strictly for educational purposes and only monitor your own local test folder (`test_folder`).

## Overview

- **Level:** Beginner
- **Estimated Time:** 2–3 hours
- **Core Concept:** File integrity monitoring using cryptographic hashing (SHA-256) with binary chunked file reading (`rb`) and safe error handling for missing or unreadable files.

## Usage

1. Place 5–10 small text files inside `test_folder/`.
2. Run the script to print the SHA-256 hash of each file.
3. Modify a single character in one file and re-run the script to observe how the resulting hash changes completely.
4. Re-run on unchanged files to confirm identical hashes.

## Why SHA-256 Is Preferred Over SHA-1 (Stretch Goal)

SHA-1 is cryptographically broken and vulnerable to collision attacks (where two different inputs produce the same hash), making it unsuitable for modern integrity or security guarantees. SHA-256 provides a larger 256-bit digest and much stronger collision resistance.
