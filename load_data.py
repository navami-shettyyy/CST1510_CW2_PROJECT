"""
load_data.py - 3: Fill the database.

Run it:  python load_data.py
"""

# ----- Imports -----

from pathlib import Path
from app_model.db import connect_database
from app_model import aids_records, cybersecurity_records, it_records
from fetch_data import ai_ds, cyber_security, it
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

# ----- Settings -----

DATA_FOLDER = Path(__file__).parent / "DATA"

# ----- Main Program -----

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    # AI and Data Science
    try:
        rows = aids_records.load_csv(conn, ai_ds)
        print(f"Loaded {rows} rows into the aids table.")
    except (OSError, KeyError, ValueError) as error:
        print("AI and Data Science: ", error)

    # Cyber Security
    try:
        rows = cybersecurity_records.load_csv(conn, cyber_security)
        print(f"Loaded {rows} rows into the cybersecurity table.")
    except (OSError, KeyError, ValueError) as error:
        print("Cyber Security: ", error)

    # IT
    try:
        rows = it_records.load_csv(conn, it)
        print(f"Loaded {rows} rows into the it table.")
    except (OSError, KeyError, ValueError) as error:
        print("IT: ", error)

    # Migrate Users
    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    
    conn.close()