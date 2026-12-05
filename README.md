# Secure File Sharing System

An academic/learning web application built with **Python (Flask)**, **Fernet symmetric encryption**, and an **HTML/Bootstrap/JavaScript** interface for uploading, encrypting, and retrieving files via 6-character share codes.

## Architecture & Workflow
```text
Sender UI (sender.html)                  Flask Backend (app.py + encryption.py)
  |-- POST /upload -------------------->   Saves uploaded file in uploads/, logs event
  |-- POST /encrypt ------------------->   Encrypts bytes via Fernet -> <CODE>.enc
  |                                        Generates 6-char uppercase UUID code
Receiver UI (receiver.html)
  |-- GET /decrypt/<code> ------------->   Checks if <CODE>.enc exists
  |-- GET /download/<code> ------------>   Decrypts <CODE>.enc -> serves file
```

## Implemented Features (Verified in Source Code)
- **Symmetric File Encryption (`backend/encryption.py`):** Uses `cryptography.fernet.Fernet` to generate/load a symmetric key (`secret.key`) and encrypt/decrypt binary files.
- **Code-Based File Retrieval (`backend/app.py`):** Generates a 6-character uppercase retrieval code (`uuid.uuid4().hex[:6].upper()`) and maps it to the original filename.
- **QR Code & PWA Support (`frontend/sender.html`, `manifest.json`):** Generates client-side QR codes using `qrcode.min.js`.
- **Activity Logging:** Appends upload and encryption events to `activity_log.txt` (exposed via `/logs`).

## Technology Stack
- **Backend:** Python 3, Flask, `cryptography` (`Fernet`)
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript, `qrcode.min.js`, `particles.js`

## Folder Structure
```text
Secure-File-Sharing-System/
├── README.md
├── .gitignore
├── requirements.txt
├── backend/
│   ├── app.py
│   ├── encryption.py
│   └── ...
└── frontend/
    ├── sender.html
    ├── receiver.html
    ├── index.html
    ├── manifest.json
    └── assets/
```

## Installation & Execution
```bash
git clone https://github.com/bnavalyal/Secure-File-Sharing-System.git
cd Secure-File-Sharing-System
pip install -r requirements.txt
cd backend
python app.py
```
Then open `http://localhost:5000/` (Sender) or `http://localhost:5000/receiver` (Receiver).

## Limitations & Security Notes (Important)
This repository is a **learning prototype** and is **not production-hardened**:
- **No user authentication or access control:** `/logs` and `/upload` are unauthenticated; `/decrypt/<code>` currently returns a placeholder JSON success message without server-side CAPTCHA verification.
- **In-memory filename registry:** `file_names` is stored in a Python dictionary and resets if the server restarts.
- **Local key storage & filename handling:** `secret.key` is stored locally alongside `app.py` (excluded from Git via `.gitignore`), `secure_filename()` sanitization is not yet applied on uploads, and Flask `debug=True` is enabled for local development.

## Future Improvements
- Add `werkzeug.utils.secure_filename()` validation and file-size limits.
- Replace in-memory `file_names` with SQLite persistence and one-time expiring download links.
- Add server-side authentication, protect `/logs`, and disable `debug=True` outside development.

## Author
**Bhoomika Vijay Navalyal** — B.Tech CSE (IoT & Blockchain), REVA University | [GitHub](https://github.com/bnavalyal)
