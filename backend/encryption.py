from cryptography.fernet import Fernet
import os

KEY_FILE = "secret.key"

def generate_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as key_file:
            key_file.write(key)

def load_key():
    return open(KEY_FILE, "rb").read()

def encrypt_file(filepath):
    generate_key()
    key = load_key()
    f = Fernet(key)

    with open(filepath, "rb") as file:
        data = file.read()

    encrypted = f.encrypt(data)

    encrypted_path = filepath + ".enc"

    with open(encrypted_path, "wb") as file:
        file.write(encrypted)

    return encrypted_path

def decrypt_file(input_path, output_path):
    from cryptography.fernet import Fernet

    # load key
    with open("secret.key", "rb") as key_file:
        key = key_file.read()

    f = Fernet(key)

    # read encrypted data
    with open(input_path, "rb") as file:
        encrypted_data = file.read()

    # decrypt
    decrypted_data = f.decrypt(encrypted_data)

    # save with correct extension
    with open(output_path, "wb") as file:
        file.write(decrypted_data)

    return output_path