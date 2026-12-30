# Study Assistant

A small Streamlit app that answers questions about your own course notes.
You paste your notes in, you ask a question, and the app finds the note that
fits best and shows you the sentence that answers it, with the note it came from.

This is a step toward RAG, not RAG: it scores keyword overlap in plain Python
instead of using embeddings or a language model.

## What it does

- Add a note: a title and the text, from the sidebar.
- Ask a question in the Chat tab and get the matching passage plus its source note.
- If no note matches, the app says so and suggests what to try.
- See every stored note in the Notes tab, and delete the ones you do not need.

## Project structure

```
study-assistant/
├── app.py            Streamlit interface (sidebar, Chat tab, Notes tab)
├── database.py       NoteDatabase class: SQLite storage
├── search.py         keyword scoring and answer building
├── requirements.txt
├── README.md
└── .gitignore
```

The interface and the logic are separate. `app.py` never touches SQL and
`search.py` never touches the screen, so each part can be tested on its own.

## How the search works

1. The question and the notes are lowercased, punctuation is removed, and the
   text is split into words.
2. Common words such as "what", "is" and "the" are ignored.
3. Every note gets a score: one point for each question word it contains in the
   body, three points when the word is in the title.
4. The highest scoring note wins. Inside it, the sentence with the most matching
   words becomes the answer, cut to about 300 characters.
5. When no note scores a point, the app returns a short fallback message.

## Run it

Python 3.12 on Windows.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens on http://localhost:8501. Notes are stored in `notes.db` next to
`app.py`. That file is in `.gitignore`, so your own notes stay off GitHub.

## Limitations

- Word matching only: a question that uses different words than the note will
  miss, and there is no spelling correction.
- One answer at a time: the app returns the best single note, not a summary of
  several.
- No AI model, no API key, no internet: the whole app runs offline.

## Next steps

- Replace keyword scoring with embeddings and a vector store.
- Send the best passages to a language model and let it write the answer.
- Keep a chat history so follow-up questions work.
