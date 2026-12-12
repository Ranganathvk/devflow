"""Repository for display name and the public profile.

Login and saved search do not use this module.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path


def db_path() -> str:
    override = os.environ.get("FIXTURE_DB", "").strip()
    if override:
        return override
    return str(Path(__file__).resolve().parents[1] / "var" / "app.db")


def connect() -> sqlite3.Connection:
    path = db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    connection = connect()
    try:
        connection.executescript(
            """
            create table if not exists users (
                id text primary key,
                email text not null unique,
                display_name text not null,
                password text not null
            );
            create table if not exists login_attempts (
                email text primary key,
                failed_count integer not null
            );
            create table if not exists saved_searches (
                id integer primary key autoincrement,
                email text not null,
                name text not null,
                filters text not null
            );
            """
        )
        count = connection.execute("select count(*) as n from users").fetchone()
        if count["n"] == 0:
            connection.execute(
                "insert into users (id, email, display_name, password) values (?, ?, ?, ?)",
                ("u1", "ada@example.com", "Ada", "secret"),
            )
        connection.commit()
    finally:
        connection.close()


def public_profile(user_id: str) -> dict | None:
    connection = connect()
    try:
        row = connection.execute(
            "select id, display_name from users where id = ?",
            (user_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        return None
    # Older clients read `name`. Newer clients read `display_name`.
    return {
        "id": row["id"],
        "name": row["display_name"],
        "display_name": row["display_name"],
    }


def update_display_name(user_id: str, display_name: str) -> bool:
    connection = connect()
    try:
        cursor = connection.execute(
            "update users set display_name = ? where id = ?",
            (display_name, user_id),
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
