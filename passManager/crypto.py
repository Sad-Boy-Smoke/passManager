import base64
from os import urandom
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

def genSalt():
    return base64.b64encode(urandom(16)).decode('utf-8')

def genKey(salt, userPass):
    kdf = Argon2id(
        salt=salt,
        length=32,
        iterations=1,
        lanes=4,
        memory_cost=64 * 1024
    )
    key = base64.urlsafe_b64encode(kdf.derive(userPass.encode()))
    return key

def encryptData(key, data):
    fernet = Fernet(key)
    return fernet.encrypt(data.encode()).decode('utf-8')

def decryptData(key, data):
    fernet = Fernet(key)
    return fernet.decrypt(data)