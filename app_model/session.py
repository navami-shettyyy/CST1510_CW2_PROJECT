"""
session.py - 4: Remember who is logged in. (st.session_state survives page reruns.)
"""

# ----- Imports -----

import streamlit as st

# ----- Session State Functions -----

def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""

def log_in(username, role):
    """Remember the logged-in user's details."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role

def log_out():
    """Clear the current login details."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    
    # Clear all three chats before someone else logs in.
    st.session_state["aids_chat"] = []
    st.session_state["cybersecurity_chat"] = []
    st.session_state["it_chat"] = []

def require_login():
    """Stop the page if the user is not logged in. Added at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Main page in the sidebar.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")