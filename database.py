from __future__ import annotations

import sqlite3


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect("defeat_the_orc.db")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    print("Verbindung hergestellt")
    return connection


def fetch_all(
    connection: sqlite3.Connection, query: str, params: list | None = None
) -> list[dict]:
    cursor = connection.cursor()
    cursor.execute(query, params or [])
    return [dict(row) for row in cursor.fetchall()]


def get_data(connection: sqlite3.Connection, table: str) -> list[dict]:
    query = f"SELECT * FROM {table}"
    return fetch_all(connection, query)


def disconnect(connection: sqlite3.Connection) -> None:
    connection.close()
    print("Verbindung getrennt")
