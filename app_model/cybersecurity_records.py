"""
cybersecurity_records.py - 3: Read and manage the Cyber Security records stored in the cybersecurity table.

The table is created using the columns selected from cyber_security.csv by RecordSource.
Each row can be found by its row_id (SQLite's built-in rowid).
"""

# ----- Imports -----

import pandas as pd

# ----- Settings -----

TABLE = "cybersecurity"

# ----- Load CSV into Database -----

def load_csv(conn, source):
    """Create a table from its CSV file and return the number of rows."""
    df = source.load()    # Load the selected columns using the RecordSource class.
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)

# ----- Read Records Functions -----

def get_columns(conn):
    """The column names of the records table."""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    return [column[0] for column in cur.description]

def get_all_records(conn):
    """Every row, as a table, with a row_id column at the front."""
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)

def count_records(conn):
    """Return the total number of records in the table."""
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    return cur.fetchone()[0]

# ----- Validate Column Names -----

def _check_column(conn, column):
    """Check whether the given column name exists in the table."""
    if column not in get_columns(conn):    # SQL placeholders (?) can protect a value, so column names are checked against the real list separately.
        raise ValueError(f"Unknown column: {column}")

# ----- Search Records -----

def search_records(conn, column, text):
    """Rows where a column contains some text."""
    _check_column(conn, column)
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))

# ----- Add, Update and Delete Records Functions -----

def add_record(conn, values):
    """INSERT one row. 'values' is a dictionary {column: value}."""
    for column in values:
        _check_column(conn, column)   # Check that each column exists in the table.
    names = ", ".join(values)   # Get the column names from the dictionary
    marks = ", ".join("?" for _ in values)    # Create one placeholder for each value
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values()))
    conn.commit()

def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
    _check_column(conn, column)
    cur = conn.cursor()
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount

def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount