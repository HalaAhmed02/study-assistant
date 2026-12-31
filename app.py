from pathlib import Path

import streamlit as st

from database import NoteDatabase
from search import answer_question

st.set_page_config(page_title="Study Assistant", layout="wide")

DB_PATH = Path(__file__).with_name("notes.db")

db = NoteDatabase(str(DB_PATH))

if "history" not in st.session_state:
    st.session_state.history = []

st.title("Study Assistant")
st.write("Ask a question and get the answer back from your own course notes.")

with st.sidebar:
    st.header("Add a note")
    with st.form("add_note_form", clear_on_submit=True):
        note_title = st.text_input("Title")
        note_body = st.text_area(
            "Note text", height=220, placeholder="Paste the note here"
        )
        saved = st.form_submit_button("Save note")

    if saved:
        if db.add_note(note_title, note_body):
            st.success("Note saved.")
        else:
            st.warning("A note needs a title and some text.")

    st.divider()
    st.metric("Notes stored", db.count_notes())

chat_tab, notes_tab = st.tabs(["Chat", "Notes"])

with chat_tab:
    question = st.text_input(
        "Your question", placeholder="What does a list store?"
    )

    if question:
        result = answer_question(question, db.get_notes())

        if result["found"]:
            st.markdown("**Answer**")
            st.write(result["answer"])
            st.caption("Source note: " + result["note"]["title"])
        else:
            st.info(result["answer"])

        if not st.session_state.history or st.session_state.history[-1] != question:
            st.session_state.history.append(question)
            st.session_state.history = st.session_state.history[-5:]

    if st.session_state.history:
        with st.expander("Recent questions"):
            for item in reversed(st.session_state.history):
                st.write("- " + item)

with notes_tab:
    notes = db.get_notes()

    if not notes:
        st.info("No notes yet. Add your first note in the sidebar.")
    else:
        head = st.columns([3, 5, 2, 1])
        head[0].markdown("**Title**")
        head[1].markdown("**Preview**")
        head[2].markdown("**Added**")
        head[3].markdown("**Delete**")

        for note in notes:
            row = st.columns([3, 5, 2, 1])
            row[0].write(note["title"])
            row[1].write(note["body"][:90].replace("\n", " ") + "...")
            row[2].write(note["created_at"])
            if row[3].button("Delete", key="delete_" + str(note["id"])):
                db.delete_note(note["id"])
                st.rerun()
