import json
import re

from redis_db import r
from schemas import RegisterUser as User

def load_users():

    data = r.get("users")

    if data:
        return json.loads(data)

    return []


def save_users(users):

    r.set("users", json.dumps(users))


def is_strong_password(password):

    if len(password) < 8:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"\d", password):
        return False

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False

    return True


def register(username, password):

    users = load_users()

    username = username.strip()

    for user in users:
        if user["username"].lower() == username.lower():
            return {
                "success": False,
                "message": "Username already exists."
            }

    if password.lower() == username.lower():
        return {
            "success": False,
            "message": "Password cannot be the same as the username."
        }

    if username.lower() in password.lower():
        return {
            "success": False,
            "message": "Password cannot contain the username."
        }

    if not is_strong_password(password):
        return {
            "success": False,
            "message": "Password must contain uppercase, lowercase, number, special character and be at least 8 characters."
        }

    if len(users) == 0:
        role = "admin"
    else:
        role = "customer"

    new_user = User(
        username=username,
        password=password,
        role=role
    )

    users.append(new_user.model_dump())

    save_users(users)

    return {
        "success": True,
        "message": "Registration Successful",
        "role": role
    }


def login(username, password):

    users = load_users()

    for user in users:

        if (
            user["username"].lower() == username.lower()
            and user["password"] == password
        ):

            return {
                "success": True,
                "message": "Login Successful",
                "user": user
            }

    return {
        "success": False,
        "message": "Invalid Username or Password"
    }


def show_users():

    return load_users()