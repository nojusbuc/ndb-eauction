from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth import bearer, check_password, create_session, get_current_user, hash_password
from db import db, log_event, r

router = APIRouter(tags=["Users"])


class RegisterBody(BaseModel):
    name: str
    surname: str
    email: str
    password: str
    birthYear: int
    address: str


class LoginBody(BaseModel):
    email: str
    password: str


def user_to_json(user):
    """Remove the password hash and turn the ObjectId into a string."""
    user["_id"] = str(user["_id"])
    user.pop("passwordHash", None)
    return user


@router.post("/register")
def register(body: RegisterBody):
    if db.users.find_one({"email": body.email}):
        raise HTTPException(400, "Email already registered")

    user = {
        "name": body.name,
        "surname": body.surname,
        "email": body.email,
        "passwordHash": hash_password(body.password),
        "birthYear": body.birthYear,
        "address": body.address,
        "ratingAvg": 0,
        "ratingCount": 0,
        "createdAt": datetime.now(timezone.utc),
    }
    user_id = str(db.users.insert_one(user).inserted_id)
    log_event("user_registered", user_id=user_id)

    return {"token": create_session(user_id), "user": user_to_json(user)}


@router.post("/login")
def login(body: LoginBody):
    user = db.users.find_one({"email": body.email})
    if user is None or not check_password(body.password, user["passwordHash"]):
        raise HTTPException(401, "Wrong email or password")
    return {"token": create_session(str(user["_id"])), "user": user_to_json(user)}


@router.post("/logout")
def logout(credentials=Depends(bearer)):
    if credentials:
        r.delete(f"session:{credentials.credentials}")
    return {"ok": True}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return user_to_json(user)


@router.get("/users/{user_id}")
def get_user(user_id: str):
    user = db.users.find_one({"_id": ObjectId(user_id)}) if ObjectId.is_valid(user_id) else None
    if user is None:
        raise HTTPException(404, "User not found")
    user = user_to_json(user)
    del user["email"], user["address"]  # don't show private info to other users
    return user
