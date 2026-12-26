"""
tests/test_project.py - 5: Automatic checks that need no internet and no API key.

Run it:  python -m pytest
"""

# ----- Imports -----

import pandas as pd
from app_model.ai import build_data_summary, ask_ai
from app_model.db import connect_database
from app_model import aids_records, cybersecurity_records, it_records
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user

# ----- Database -----

def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn

# ----- Users -----

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True

def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False

def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False

def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]

# ----- Data (AI and Data Science) -----

def make_aids_records(tmp_path):
    """Create a temporary AI and Data Science table."""
    conn = make_db(tmp_path)
    pd.DataFrame({"subject": ["Databases", "Programming"],"score": [78, 80]}).to_sql("aids", conn, index=False)
    return conn

def test_aids_add_update_delete(tmp_path):
    conn = make_aids_records(tmp_path)
    aids_records.add_record(conn, {"subject": "Statistics", "score": 90})
    assert aids_records.count_records(conn) == 3
    aids_records.update_record(conn, 1, "score", 85)
    assert aids_records.get_all_records(conn).iloc[0]["score"] == 85
    aids_records.delete_record(conn, 1)
    assert aids_records.count_records(conn) == 2

def test_aids_search_finds_a_known_row(tmp_path):
    conn = make_aids_records(tmp_path)
    assert len(aids_records.search_records(conn, "subject", "Databases")) == 1

def test_aids_unknown_column_is_blocked(tmp_path):
    conn = make_aids_records(tmp_path)
    try:
        aids_records.search_records(conn, "unknown_column", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass

# ----- Data (Cyber Security) -----

def make_cybersecurity_records(tmp_path):
    """Create a temporary Cyber Security table."""
    conn = make_db(tmp_path)
    pd.DataFrame({"service": ["VPN", "Email"], "failed_logins": [1, 3]}).to_sql("cybersecurity", conn, index=False)    
    return conn

def test_cybersecurity_add_update_delete(tmp_path):
    conn = make_cybersecurity_records(tmp_path)
    cybersecurity_records.add_record(conn, {"service": "Library", "failed_logins": 5})    
    assert cybersecurity_records.count_records(conn) == 3
    cybersecurity_records.update_record(conn, 1, "failed_logins", 2)    
    assert cybersecurity_records.get_all_records(conn).iloc[0]["failed_logins"] == 2    
    cybersecurity_records.delete_record(conn, 1)
    assert cybersecurity_records.count_records(conn) == 2

def test_cybersecurity_search_finds_a_known_row(tmp_path):
    conn = make_cybersecurity_records(tmp_path)
    assert len(cybersecurity_records.search_records(conn, "service", "VPN")) == 1

def test_cybersecurity_unknown_column_is_blocked(tmp_path):
    conn = make_cybersecurity_records(tmp_path)
    try:
        cybersecurity_records.search_records(conn, "unknown_column", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass

# ----- Data (IT) -----

def make_it_records(tmp_path):
    """Create a temporary IT table."""
    conn = make_db(tmp_path)
    pd.DataFrame({"service": ["Portal", "Email"], "missed_checks": [0, 1]}).to_sql("it", conn, index=False)    
    return conn

def test_it_add_update_delete(tmp_path):
    conn = make_it_records(tmp_path)
    it_records.add_record(conn, {"service": "Storage", "missed_checks": 3})    
    assert it_records.count_records(conn) == 3
    it_records.update_record(conn, 1, "missed_checks", 2)    
    assert it_records.get_all_records(conn).iloc[0]["missed_checks"] == 2    
    it_records.delete_record(conn, 1)
    assert it_records.count_records(conn) == 2

def test_it_search_finds_a_known_row(tmp_path):
    conn = make_it_records(tmp_path)
    assert len(it_records.search_records(conn, "service", "Portal")) == 1

def test_it_unknown_column_is_blocked(tmp_path):
    conn = make_it_records(tmp_path)
    try:
        it_records.search_records(conn, "unknown_column", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass

# ----- AI (No Network: A Fake Client Stands In) -----

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()

def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text

def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text

def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}

def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))

def test_expert_and_history_are_sent():
    client = FakeClient()
    df = pd.DataFrame({"score": [80, 105]})
    history = [{"role": "user", "content": "How many scores?"},
               {"role": "assistant", "content": "Two."},]
    ask_ai("Which is highest?", df, history=history, client=client, expert="Data quality tutor")
    assert "Data quality tutor" in client.sent[0]["content"]
    assert client.sent[2] == history[0]
    assert client.sent[3] == history[1]
    assert client.sent[-1]["content"] == "Which is highest?"