import hashlib,secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
hasher=PasswordHasher()
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def new_token():return secrets.token_urlsafe(32)
def verify(encoded,password):
 try:return hasher.verify(encoded,password)
 except VerificationError:return False
