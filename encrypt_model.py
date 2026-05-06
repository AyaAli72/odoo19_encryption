import os
import tarfile
import secrets
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

# ========== Configuration ==========
SOURCE_DIR = "original_models"       
KEY_FILE = "key.bin"
ENCRYPTED_DIR = "modules_encrypted"   

def create_tar_gz(source_dir, output_tar):
    with tarfile.open(output_tar, "w:gz") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))
    print(f" Compressed {source_dir} -> {output_tar}")

def encrypt_aes_cbc(input_file, output_file, key):
    with open(input_file, 'rb') as f:
        plaintext = f.read()

    iv = secrets.token_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    padded_data = pad(plaintext, AES.block_size)
    ciphertext = cipher.encrypt(padded_data)

    with open(output_file, 'wb') as f:
        f.write(iv + ciphertext)
    print(f" Encrypted {input_file} -> {output_file}")

def generate_key():
    key = secrets.token_bytes(32)
    with open(KEY_FILE, 'wb') as f:
        f.write(key)
    print(f" Key saved to {KEY_FILE}")
    return key

if __name__ == "__main__":
    # Create output directory if it doesn't exist
    os.makedirs(ENCRYPTED_DIR, exist_ok=True)
    key = generate_key()

    # If SOURCE_DIR doesn't exist, print error and exit
    if not os.path.isdir(SOURCE_DIR):
        print(f" Source directory '{SOURCE_DIR}' not found.")
        exit(1)

    # List all subdirectories inside SOURCE_DIR (each is a module)
    modules = [d for d in os.listdir(SOURCE_DIR) if os.path.isdir(os.path.join(SOURCE_DIR, d))]
    if not modules:
        print(f" No module subdirectories found in '{SOURCE_DIR}'.")
        exit(1)

    for module_name in modules:
        module_path = os.path.join(SOURCE_DIR, module_name)
        tar_path = f"{module_name}.tar.gz"
        enc_path = os.path.join(ENCRYPTED_DIR, f"{module_name}.enc")

        print(f"\n Processing module: {module_name}")
        create_tar_gz(module_path, tar_path)
        encrypt_aes_cbc(tar_path, enc_path, key)
        os.remove(tar_path)   # clean up intermediate tar

    print("\n All modules encrypted successfully.")