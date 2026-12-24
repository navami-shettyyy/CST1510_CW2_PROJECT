"""
pages/2_Cyber_Security.py - 4: Cyber Security
"""

# ----- Imports -----

import streamlit as st
import sqlite3
from app_model.db import connect_database
from app_model.cybersecurity_records import count_records, get_all_records, get_columns, search_records
from app_model.cybersecurity_records import add_record, update_record, delete_record
from app_model.session import require_login

# ----- Page Settings -----

st.set_page_config(page_title="Cyber Security", layout="wide")
require_login()

# ----- Background Using CSS -----

st.markdown("""
<style>
.stMain {
    background-color: rgba(140, 90, 210, 0.20);
}
</style>
""", unsafe_allow_html=True)

# ----- Database Connection -----

conn = connect_database()

try:
    columns = get_columns(conn)
except sqlite3.OperationalError:    # The cybersecurity table does not exist yet.
    conn.close()
    st.info("Could not read the cybersecurity table. The database has no data yet. Check the databse.")
    st.stop()

# ----- Column Selections and Settings -----

check_column = "failed_logins"
text_columns = ["status", "service", "device", "account"]
number_columns = ["failed_logins"]
minimum = 0
highlight = "Active Incident"

# ----- Record Classification -----

def status_of(failed_logins):
    """Classify a login record as 'Normal' or 'Suspicious' or 'Active Incident' by its number of failed logins."""
    if failed_logins >= 5:
        return "Active Incident"
    if failed_logins >= 3:
        return "Suspicious"
    return "Normal"

# ----- Page -----

st.title("Cyber Security")

# ----- Tabs -----

home_tab, data_tab, dashboard_tab, manage_tab = st.tabs(["Home", "Data", "Dashboard", "Manage"])

# ----- Home Tab -----

with home_tab:
    st.subheader("Incident Console")
    st.write("Each simulated log counts the number of failed login attempts within 10 minutes. 0–2 failed logins are Normal, 3–4 are Suspicious and 5 or more indicate an Active Incident.")
    st.caption("The dashboard shows all the login counts. Group by 'status' in the dashboard and select 'Normal' to apply filter and see normal login activity records only.")

# ----- Manage Tab: Add, Edit and Delete Rows -----

with manage_tab:
    add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

    # Add a Record
    with add_tab:
        with st.form("add_form"):
            values = {}
            for column in columns:
                if column in number_columns:
                    values[column] = st.number_input(column, min_value=minimum, value=0, step=1)
                else:
                    values[column] = st.text_input(column).strip()
            if st.form_submit_button("Add row"):
                if "" in values.values():
                    st.error("Fill in every text box.")
                else:
                    add_record(conn, values)
                    st.success("Row added.")

    # Edit a Record
    with edit_tab:
        row_id = st.number_input("row_id (shown on the Data tab)", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Column to change", columns, key="edit_col")
        if column in number_columns:
            new_value = st.number_input("New value", min_value=minimum, value=0, step=1, key="edit_number")
        else:
            new_value = st.text_input("New value", key="edit_text").strip()
        if st.button("Save change"):
            if new_value == "":
                st.error("Enter a value.")
            elif update_record(conn, int(row_id), column, new_value):
                st.success("Updated.")
            else:
                st.error("No row has that id.")

    # Delete a Record
    with delete_tab:
        delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
        sure = st.checkbox(f"Yes, delete row {delete_id} for good")
        if st.button("Delete row", disabled=not sure):
            if delete_record(conn, int(delete_id)):
                st.success("Deleted.")
            else:
                st.error("No row has that id.")

# ----- Read Records -----

df = get_all_records(conn)

df["status"] = df[check_column].apply(status_of)

home_tab.metric("Total Rows",len(df))
home_tab.metric(highlight,len(df[df["status"] == highlight]))

# ----- Data Tab: Look at the Data, Search it, Filter it and Sort it -----

with data_tab:

    # Search
    left, right = st.columns([1, 2])
    search_column = left.selectbox("Search in column", columns)
    search_text = right.text_input("Contains")
    result = df
    if search_text:
        result = search_records(conn, search_column, search_text)
        result["status"] = result[check_column].apply(status_of)

    # Filter by a Numerical Range
    if not result.empty:
        low, high = int(result[check_column].min()), int(result[check_column].max())
        if low < high:
            chosen = st.slider(f"{check_column} range", low, high, (low, high))
            result = result[result[check_column].between(*chosen)]

    # Sort
    sort_column = st.selectbox("Sort by", result.columns)
    largest_first = st.checkbox("Largest first", value=True)
    result = result.sort_values(sort_column, ascending=not largest_first)

    # Display the Records
    st.caption(f"Showing {len(result)} of {count_records(conn)} rows")
    st.dataframe(result, hide_index=True)

conn.close()

# ----- Dashboard Tab: Numbers and Charts About the Data -----

with dashboard_tab:

    # Choose What to Look At
    category = st.selectbox("Group by (text column)", text_columns)
    value = st.selectbox("Measure (number column)", number_columns)

    # Filter
    choices = sorted(df[category].dropna().unique())
    chosen = st.multiselect(f"Show these {category} values", choices, default=choices)
    chart = df[df[category].isin(chosen)].dropna(subset=[value])

    if chart.empty:
        st.warning("No rows match these filters.")

    else:

        # Headline Numbers
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", len(chart))
        c2.metric(f"Average {value}", round(chart[value].mean(), 2))
        c3.metric(f"Highest {value}", chart[value].max())

        # Charts
        left, right = st.columns(2)
        left.subheader(f"Rows per {category}")
        left.bar_chart(chart[category].value_counts())
        right.subheader(f"Average {value} per {category}")
        right.bar_chart(chart.groupby(category)[value].mean())
    
        st.subheader(f"Every row: {value}")
        st.line_chart(chart[value].reset_index(drop=True))