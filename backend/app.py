from flask import Flask, request, send_file, jsonify, send_from_directory
import os
import uuid
import shutil
from encryption import encrypt_file, decrypt_file
from datetime import datetime

app = Flask(__name__)

# ===========================
# 📁 PATH SETUP
# ===========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

print("FRONTEND PATH:", FRONTEND_DIR)

# ===========================
# 📁 UPLOAD FOLDER
# ===========================
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ===========================
# 📝 LOG FUNCTION
# ===========================
def log_event(message):
    with open("activity_log.txt", "a") as f:
        f.write(f"{datetime.now()} - {message}\n")

# ===========================
# 🧠 STORE ORIGINAL FILENAMES
# ===========================
file_names = {}

# =========================================================
# 🌐 FRONTEND ROUTES
# =========================================================

@app.route('/')
def sender():
    return send_from_directory(FRONTEND_DIR, 'sender.html')

@app.route('/receiver')
def receiver():
    return send_from_directory(FRONTEND_DIR, 'receiver.html')

# =========================================================
# 📤 UPLOAD
# =========================================================
@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    filename = file.filename
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    print(f"[INFO] Uploaded file: {filename}")
    log_event(f"File uploaded: {filename}")

    return jsonify({
        "message": "Uploaded successfully",
        "filename": filename
    })

# =========================================================
# 🔐 ENCRYPT
# =========================================================
@app.route("/encrypt", methods=["POST"])
def encrypt():

    data = request.get_json()
    filename = data.get("filename")

    if not filename:
        return jsonify({"error": "Filename missing"}), 400

    filepath = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(filepath):
        return jsonify({"error": "File not found"}), 404

    # Encrypt file
    encrypted_path = encrypt_file(filepath)

    # Generate code
    code = uuid.uuid4().hex[:6].upper()

    # Save encrypted file as CODE.enc
    new_encrypted_path = os.path.join(UPLOAD_FOLDER, f"{code}.enc")

    if os.path.exists(new_encrypted_path):
        os.remove(new_encrypted_path)

    shutil.copy(encrypted_path, new_encrypted_path)

    # Store original filename
    file_names[code] = filename

    print("ORIGINAL FILE:", encrypted_path)
    print("SAVED AS:", new_encrypted_path)

    print(f"[INFO] File encrypted. Code: {code}")
    log_event(f"File encrypted: {filename} | Code: {code}")

    return jsonify({
        "code": code
    })

# =========================================================
# 🔓 DECRYPT (CAPTCHA SUCCESS MESSAGE)
# =========================================================
@app.route("/decrypt/<code>", methods=["GET"])
def decrypt(code):
    try:
        code = code.upper()

        encrypted_path = os.path.join(UPLOAD_FOLDER, f"{code}.enc")

        if not os.path.exists(encrypted_path):
            return jsonify({
                "status": "error",
                "message": "Invalid code or file not found"
            }), 404

        print(f"[INFO] CAPTCHA verified for code: {code}")

        return jsonify({
            "status": "success",
            "message": "CAPTCHA entered successfully"
        })

    except Exception as e:
        print("ERROR IN DECRYPT:", str(e))   # 👈 VERY IMPORTANT
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
# =========================================================
# ⬇ DOWNLOAD (ALL FILE TYPES SUPPORT)
# =========================================================
@app.route("/download/<code>", methods=["GET"])
def download(code):
    try:
        code = code.upper()

        encrypted_path = os.path.join(UPLOAD_FOLDER, f"{code}.enc")

        if not os.path.exists(encrypted_path):
            return "❌ Invalid Code", 404

        original_filename = file_names.get(code, f"file_{code}")

        decrypted_path = os.path.join(UPLOAD_FOLDER, "decrypted_" + original_filename)

        decrypt_file(encrypted_path, decrypted_path)

        print(f"[INFO] File downloaded using code: {code}")

        return send_file(decrypted_path, as_attachment=False)

    except Exception as e:
        print("ERROR IN DOWNLOAD:", str(e))
        return str(e), 500
# =========================================================
# 📜 LOGS
# =========================================================
@app.route('/logs')
def get_logs():
    try:
        with open("activity_log.txt", "r") as f:
            return f.read()
    except:
        return "No logs yet"

# =========================================================
# 📱 PWA FILES
# =========================================================
@app.route('/manifest.json')
def manifest():
    return send_from_directory(FRONTEND_DIR, 'manifest.json')

@app.route('/icon.png')
def icon():
    return send_from_directory(FRONTEND_DIR, 'icon.png')

# =========================================================
# 🚀 RUN SERVER
# =========================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)