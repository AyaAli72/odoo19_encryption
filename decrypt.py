#!/usr/bin/env python3
import os
import sys
import tarfile
import subprocess
import glob
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

KEY_FILE = "/run/secrets/key.bin"
ENCRYPTED_DIR = "/modules_encrypted"     
TMPFS_MOUNT = "/secure_modules"

def decrypt_aes_cbc(input_file, output_file, key):
    with open(input_file, 'rb') as f:
        iv = f.read(16)
        ciphertext = f.read()
    cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    decrypted_padded = cipher.decrypt(ciphertext)
    try:
        decrypted = unpad(decrypted_padded, AES.block_size)
    except ValueError:
        # If unpadding fails (e.g., no padding used), use raw decrypted data
        decrypted = decrypted_padded
    with open(output_file, 'wb') as f:
        f.write(decrypted)

def main():
    # Create and mount tmpfs if not already mounted (Docker tmpfs may pre-mount)
    if not os.path.exists(TMPFS_MOUNT):
        os.makedirs(TMPFS_MOUNT, exist_ok=True)
        subprocess.run(
            ["mount", "-t", "tmpfs", "-o", "size=200m", "tmpfs", TMPFS_MOUNT],
            check=True
        )

    # Read the encryption key
    if not os.path.exists(KEY_FILE):
        print(f" Key file not found at {KEY_FILE}")
        sys.exit(1)

    with open(KEY_FILE, 'rb') as f:
        key = f.read()

    # Find all encrypted module files
    enc_files = sorted(glob.glob(os.path.join(ENCRYPTED_DIR, "*.enc")))
    if not enc_files:
        print(" No encrypted modules found.")
        sys.exit(1)

    # Process each encrypted module
    for enc_path in enc_files:
        module_name = os.path.splitext(os.path.basename(enc_path))[0]
        tar_path = os.path.join(TMPFS_MOUNT, f"{module_name}.tar.gz")

        print(f"Decrypting {module_name}...")
        decrypt_aes_cbc(enc_path, tar_path, key)

        with tarfile.open(tar_path, 'r:gz') as tar:
            tar.extractall(path=TMPFS_MOUNT)

        os.remove(tar_path)
        print(f" {module_name} ready at {os.path.join(TMPFS_MOUNT, module_name)}")

    # Change ownership to the Odoo user so Odoo can read the modules
    subprocess.run(["chown", "-R", "odoo:odoo", TMPFS_MOUNT], check=True)

    print(" All modules decrypted, extracted, and permissions fixed.")

if __name__ == "__main__":
    main()