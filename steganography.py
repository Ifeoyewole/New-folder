import os
import base64
from PIL import Image
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def derive_key(password: str, salt: bytes):
    """Turns your password into a secure 256-bit AES key."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def text_to_bin(data_bytes):
    return ''.join(format(byte, '08b') for byte in data_bytes)

def bin_to_bytes(binary):
    byte_list = [int(binary[i:i+8], 2) for i in range(0, len(binary), 8)]
    return bytes(byte_list)

def encode():
    img_path = input("Enter source PNG image name: ")
    password = input("Enter a strong password: ")
    secret_message = input("Enter the message to hide: ")
    
    # 1. Encrypt the message
    salt = os.urandom(16) # Random salt for security
    key = derive_key(password, salt)
    fernet = Fernet(key)
    encrypted_msg = fernet.encrypt(secret_message.encode())
    
    # 2. Prepare data (Salt + Encrypted Message + Sentinel)
    # We store the salt first so the decoder can find it
    data_to_hide = salt + encrypted_msg
    binary_data = text_to_bin(data_to_hide) + '1111111111111110'
    
    # 3. Embed into Image
    img = Image.open(img_path).convert('RGB')
    pixels = img.load()
    width, height = img.size
    data_idx = 0
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            if data_idx < len(binary_data):
                r = (r & ~1) | int(binary_data[data_idx]); data_idx += 1
            if data_idx < len(binary_data):
                g = (g & ~1) | int(binary_data[data_idx]); data_idx += 1
            if data_idx < len(binary_data):
                b = (b & ~1) | int(binary_data[data_idx]); data_idx += 1
            pixels[x, y] = (r, g, b)
            if data_idx >= len(binary_data): break
        if data_idx >= len(binary_data): break

    output_name = input("Enter output filename (e.g., protected.png): ")
    img.save(output_name)
    print(f"Success! Message encrypted and hidden in {output_name}")

def decode():
    img_path = input("Enter the image to decode: ")
    password = input("Enter the password: ")
    
    img = Image.open(img_path).convert('RGB')
    pixels = img.load()
    binary_data = ""
    width, height = img.size
    
    # 1. Extract bits
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            binary_data += str(r & 1) + str(g & 1) + str(b & 1)
            if binary_data.endswith('1111111111111110'):
                break
        if binary_data.endswith('1111111111111110'): break
    
    # 2. Separate Salt and Ciphertext
    all_bytes = bin_to_bytes(binary_data[:-16])
    salt = all_bytes[:16]
    encrypted_msg = all_bytes[16:]
    
    # 3. Decrypt
    try:
        key = derive_key(password, salt)
        fernet = Fernet(key)
        decrypted_msg = fernet.decrypt(encrypted_msg).decode()
        print(f"Decrypted Message: {decrypted_msg}")
    except Exception:
        print("Error: Wrong password or corrupted data.")

# Main Menu
choice = input("1. Encode & Encrypt\n2. Decode & Decrypt\nChoice: ")
if choice == '1': encode()
elif choice == '2': decode()