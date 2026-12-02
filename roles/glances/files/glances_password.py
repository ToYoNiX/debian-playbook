# Writes the Glances password file the way glances/password.py does:
# "salt$hash", hash being pbkdf2 of (pbkdf2 of the password) with that salt.
# Reads the password on stdin and the file path as the first argument.
# Leaves the file alone when it already holds this password, so a run only
# reports a change (and restarts Glances) when the password really changed.
import hashlib
import os
import sys
import uuid


def pbkdf2(text, salt=""):
    return hashlib.pbkdf2_hmac("sha256", text.encode(), salt.encode(), 100000, dklen=128).hex()


path = sys.argv[1]
password = pbkdf2(sys.stdin.read())

try:
    with open(path) as f:
        salt, stored = f.read().strip().split("$")
    if pbkdf2(password, salt) == stored:
        sys.exit(0)
except (OSError, ValueError):
    pass

salt = uuid.uuid4().hex
os.umask(0o077)
with open(path, "w") as f:
    f.write(salt + "$" + pbkdf2(password, salt))
print("changed")
