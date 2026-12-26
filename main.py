"""
main.py - 4: The main page. Register and log in here.
Creates the database and loads the 3 CSV datasets if the database does not exist yet.
Run it:  streamlit run main.py
"""

# ----- Imports -----

import streamlit as st
from app_model.db import DB_PATH, connect_database
from app_model.schema import create_user_table
from app_model import aids_records, cybersecurity_records, it_records
from fetch_data import ai_ds, cyber_security, it
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

# ----- Page Settings -----

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

# ----- Database Connection -----

# Check whether the database exists.
database_exists = DB_PATH.exists()

conn = connect_database()
create_user_table(conn)

# Load the 3 datasets if the database is newly created.
if not database_exists:
    aids_records.load_csv(conn, ai_ds)
    cybersecurity_records.load_csv(conn, cyber_security)
    it_records.load_csv(conn, it)

# ----- Main Page -----

st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left sidebar and choose: **AI and Data Science**, **Cyber Security** or **IT**.")
    if st.button("Log out"):
        log_out()
        conn.close()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    # Login Tab
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])    # The username and role stored in the database.
                conn.close()
                st.rerun()
            else:
                st.error(message)

    # Register Tab
    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()