"""
pages/1_AI_and_Data_Science.py - 4: AI and Data Science
"""

# ----- Imports -----

import streamlit as st
import sqlite3
from app_model.db import connect_database
from app_model.aids_records import count_records, get_all_records, get_columns, search_records
from app_model.aids_records import add_record, update_record, delete_record
from app_model.session import require_login
from app_model.ai import AI_PROVIDER, find_api_key, ask_ai

# ----- Page Settings -----

st.set_page_config(page_title="AI and Data Science", layout="wide")
require_login()

# ----- Background Using CSS -----

st.markdown("""
<style>
.stMain {
    background-color: rgba(60, 130, 230, 0.20);
}
</style>
""", unsafe_allow_html=True)

# ----- Database Connection -----

conn = connect_database()

try:
    columns = get_columns(conn)
except sqlite3.OperationalError:    # The aids table does not exist yet.
    conn.close()
    st.info("Could not read the aids table. The database has no data yet. Check the database.")
    st.stop()

# ----- Column Selections and Settings -----

check_column = "score"
text_columns = ["status", "subject", "class_group"]
number_columns = ["study_hours", "attendance_pct", "score"]
minimum = None    # Allow negative scores so we can flag them as quality problems.
highlight = "Quality Problem"

# ----- AI Settings -----

chat = "aids_chat"
example = "How many scores have a Quality Problem?"
expert = ("You are an AI and Data Science expert assistant checking student data quality. "
          "A score from 0 to 100 inclusive is Usable. Any other score is a Quality Problem. "
          "This checks the score range, not whether the student passed.")

# ----- Record Classification -----

def status_of(score):
    """Check whether the scores are in the allowed range and classify them as 'Usable' or 'Quality Problem'."""
    if score < 0 or score > 100:
        return "Quality Problem"
    return "Usable"

# ----- Page -----

st.title("AI and Data Science")

# ----- Tabs -----

home_tab, data_tab, dashboard_tab, manage_tab, ai_tab = st.tabs(["Home", "Data", "Dashboard", "Manage", "Ask AI"])

# ----- Home Tab -----

with home_tab:
    st.subheader("Dataset Health Console")
    st.write("Scores between 0 and 100 (inclusive) are usable. Any other scores out of this range have a quality problem.")
    st.caption("The dashboard shows all the available scores. Group by 'status' in the dashboard and select 'Usable' to apply filter and see valid scores only.")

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

# ----- Data Tab: Look at the Data, Search, Filter, Sort and Display It -----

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

    # Choose What to Look At (Select the Category and Measurement)
    category = st.selectbox("Group by (text column)", text_columns)
    value = st.selectbox("Measure (number column)", number_columns)

    # Filter
    choices = sorted(df[category].dropna().unique())
    chosen = st.multiselect(f"Show these {category} values", choices, default=choices)
    chart = df[df[category].isin(chosen)].dropna(subset=[value])

    if chart.empty:
        st.warning("No rows match these filters.")

    else:

        # Headline Numbers (Summary Metrics)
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

# ----- Ask AI Tab: Chat With An AI About Your Data.-----

with ai_tab:
    st.subheader("Ask AI about this dataset.")
    st.write("Try asking: ", example)
    st.caption(f"Provider: {AI_PROVIDER}")
    st.caption(f"{AI_PROVIDER} receives a summary of all rows, 5 sample rows and this chat.")

    api_key = find_api_key()
    if not api_key or api_key == "paste-your-key-here":
        st.info("This page needs an API key. Add AI_API_KEY to .streamlit/secrets.toml and restart Streamlit.\n\n"
                "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
                "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
                "3. Paste your key in it, then restart the app.")

    elif df.empty:
        st.info("The database/table is empty. Add a record in Manage first.")

    else:

        # Create an empty conversation and keep a separate chat history for this domain.
        if chat not in st.session_state:
            st.session_state[chat] = []

        # Display previous messages.
        for message in st.session_state[chat]:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        # Get the user's question.
        question = st.chat_input("Ask a question about the data")

        if question:

            with st.chat_message("user"):
                st.write(question)

            # Send the question to the AI.
            with st.spinner("Thinking..."):
                answer = ask_ai(question, df, api_key, st.session_state[chat], expert=expert)

            # Display the AI's answer.
            with st.chat_message("assistant"):
                st.write(answer)

            # Save the question and answer in the conversation.
            st.session_state[chat] += [{"role": "user", "content": question},
                                       {"role": "assistant", "content": answer},]

        # Clear this domain's conversation.
        if st.session_state[chat] and st.button("Clear chat"):
            st.session_state[chat] = []
            st.rerun()