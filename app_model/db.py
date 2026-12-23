"""
db.py - 3: How the rest of the project connects to the database.
"""

# ----- Imports -----

import sqlite3
from pathlib import Path

# ----- Settings -----

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"

# ----- Database Connection -----

def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)