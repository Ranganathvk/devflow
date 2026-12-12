"""HTTP handlers for the profile fixture.

Login and saved search each open SQLite, validate the body, and build the
response themselves. Display name and the public profile go through users.py.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import asynccontextmanager

from fastapi import Body, FastAPI, HTTPException

from app.users import db_path, init_db, public_profile, update_display_name


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/login")
def login(body: dict = Body(...)) -> dict:
    email = body.get("email", "")
    password = body.get("password", "")
    if not isinstance(email, str) or "@" not in email or not email.strip():
        raise HTTPException(status_code=400, detail="invalid email")
    if not isinstance(password, str) or not password.strip():
        raise HTTPException(status_code=400, detail="password required")
    connection = sqlite3.connect(db_path())
    connection.row_factory = sqlite3.Row
    try:
        user = connection.execute(
            "select id, password from users where email = ?",
            (email.strip(),),
        ).fetchone()
        if user is None or user["password"] != password:
            current = connection.execute(
                "select failed_count from login_attempts where email = ?",
                (email.strip(),),
            ).fetchone()
            count = (current["failed_count"] if current else 0) + 1
            if current is None:
                connection.execute(
                    "insert into login_attempts (email, failed_count) values (?, ?)",
                    (email.strip(), count),
                )
            else:
                connection.execute(
                    "update login_attempts set failed_count = ? where email = ?",
                    (count, email.strip()),
                )
            connection.commit()
            return {"ok": False, "failed_attempts": count}
        connection.execute("delete from login_attempts where email = ?", (email.strip(),))
        connection.commit()
        return {"ok": True, "user_id": user["id"], "token": "demo-token"}
    finally:
        connection.close()


@app.patch("/users/{user_id}/display-name")
def change_display_name(user_id: str, body: dict = Body(...)) -> dict:
    if "display_name" not in body or body["display_name"] is None:
        raise HTTPException(status_code=400, detail="display_name required")
    if not update_display_name(user_id, body["display_name"]):
        raise HTTPException(status_code=404, detail="user not found")
    profile = public_profile(user_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="user not found")
    return profile


@app.post("/saved-searches")
def create_saved_search(body: dict = Body(...)) -> dict:
    email = body.get("email", "")
    name = body.get("name", "")
    filters = body.get("filters")
    if not isinstance(email, str) or "@" not in email or not email.strip():
        raise HTTPException(status_code=400, detail="invalid email")
    if not isinstance(name, str) or not name.strip():
        raise HTTPException(status_code=400, detail="name required")
    if not isinstance(filters, dict) or not filters:
        raise HTTPException(status_code=400, detail="filters required")
    connection = sqlite3.connect(db_path())
    connection.row_factory = sqlite3.Row
    try:
        cursor = connection.execute(
            "insert into saved_searches (email, name, filters) values (?, ?, ?)",
            (email.strip(), name.strip(), json.dumps(filters)),
        )
        connection.commit()
        return {
            "id": cursor.lastrowid,
            "email": email.strip(),
            "name": name.strip(),
            "filters": filters,
        }
    finally:
        connection.close()


@app.get("/users/{user_id}/profile")
def read_profile(user_id: str) -> dict:
    profile = public_profile(user_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="user not found")
    return profile
