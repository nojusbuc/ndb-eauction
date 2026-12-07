# Password hashing and login sessions stored in Redis.
import secrets

import bcrypt
from bson import ObjectId
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db import db, r

SESSION_SECONDS = 24 * 60 * 60

# Reads the "Authorization: Bearer <token>" header (also adds the Authorize button in Swagger)
bearer = HTTPBearer(auto_error=False)


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_session(user_id):
    """Create a random token and store token -> user id in Redis for 24 h."""
    token = secrets.token_hex(16)
    r.set(f"session:{token}", user_id, ex=SESSION_SECONDS)
    return token


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    """Endpoint dependency: returns the logged-in user or responds with 401."""
    if credentials is None:
        raise HTTPException(401, "Not logged in")
    user_id = r.get(f"session:{credentials.credentials}")
    if user_id is None:
        raise HTTPException(401, "Session expired, log in again")
    return db.users.find_one({"_id": ObjectId(user_id)})
