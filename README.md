ADVANCED CRYPTO UTILITY DASHBOARD
=================================

A modern, graphical desktop application built with Python and the Flet framework for performing cryptographic operations and file analysis. This project is an improved, Flet-based graphical version of a similar utility project that was previously uploaded [source: 1]. 

By transitioning from a standard terminal interface to a dark-themed GUI, this version offers a much smoother user experience with real-time system logs, an asynchronous file picker, and interactive dialogs.

FEATURES
--------
* Modern Flet GUI: A sleek, responsive, dark-themed interface featuring an integrated "System Logs" terminal right on the dashboard.
* Asynchronous File Picker: Select files easily using your operating system's native file dialog.
* Salted Hashing: Securely generate hashes for any file using a 16-byte random salt. Supported algorithms include:
  - MD5
  - SHA-1
  - SHA-256
  - SHA-3 (Keccak)
  - Option to compute all of the above simultaneously.
* 2FA Integrity Checker: Verify that a file has not been tampered with since it was last hashed. This action is protected by a simulated Two-Factor Authentication (OTP) dialog to ensure authorized access.
* Shannon Entropy Analysis: Calculate the Shannon Entropy of any file to measure its randomness and information density.

TECH STACK & REQUIREMENTS
-------------------------
* Language: Python 3.8+
* Framework: Flet (for the UI)
* Standard Libraries: hashlib, math, os, secrets

INSTALLATION
------------
1. Clone or download this repository.
2. Install the required Flet dependency via pip:
   pip install flet

HOW TO USE
----------
1. Launch the app:
   python main.py

2. Select a File: Click the "Browse File" button to pick the file you want to analyze.

3. Generate Hashes: Select your preferred algorithm from the dropdown and click "Hash File". A .hash file will be generated in the same directory as your target file, containing the algorithm, the salt (in hex), and the resulting hash.

4. Check Integrity: Click "Check Integrity (2FA)". The system will simulate sending an OTP to the built-in system log. Enter the 6-digit OTP into the popup dialog to authorize the check. The app will then cross-reference the file's current state with the saved .hash file to detect any tampering.

5. Calculate Entropy: Click "Calculate Entropy" to get a mathematical representation of the file's randomness (useful for detecting encrypted or highly compressed data).
