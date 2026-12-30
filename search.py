import re
import string

# Words that are too common to help matching.
STOPWORDS = {
    "a", "about", "after", "all", "also", "an", "and", "any", "are", "as", "at",
    "be", "been", "but", "by", "can", "could", "did", "do", "does", "for", "from",
    "had", "has", "have", "how", "i", "if", "in", "into", "is", "it", "its", "just",
    "me", "my", "no", "not", "of", "on", "or", "our", "should", "so", "some",
    "tell", "than", "that", "the", "their", "them", "then", "there", "these",
    "they", "this", "to", "too", "us", "was", "we", "were", "what", "when",
    "where", "which", "who", "why", "will", "with", "would", "you", "your",
}

TITLE_WEIGHT = 3
MAX_PASSAGE = 300

NO_NOTES = (
    "There are no notes yet. Add your first note in the sidebar, then ask again."
)
NO_MATCH = (
    "I could not find that in your notes. Try a different word or a shorter "
    "question, or add a note about it in the sidebar."
)


def words(text):
    """Lowercase the text, drop punctuation and stopwords, return a list of words."""
    text = (text or "").lower().replace("-", " ")
    text = text.translate(str.maketrans("", "", string.punctuation))
    return [word for word in text.split() if word and word not in STOPWORDS]


def sentences(text):
    """Split a block of text into sentences."""
    parts = re.split(r"(?<=[.!?])\s+|\n+", text or "")
    return [part.strip() for part in parts if part.strip()]


def contains(word, word_set):
    """True when the word is in the set, or starts a longer word in it."""
    if word in word_set:
        return True
    if len(word) < 4:
        return False
    return any(other.startswith(word) for other in word_set)


def score_note(question_words, note):
    """Count how many question words the note holds, with the title worth more."""
    title_words = set(words(note["title"]))
    body_words = set(words(note["body"]))
    score = 0
    for word in question_words:
        if contains(word, title_words):
            score += TITLE_WEIGHT
        if contains(word, body_words):
            score += 1
    return score


def best_passage(question_words, body):
    """Return the sentence in the body that holds the most question words."""
    best_sentence = ""
    best_hits = 0
    for sentence in sentences(body):
        sentence_words = set(words(sentence))
        hits = sum(1 for word in question_words if contains(word, sentence_words))
        if hits > best_hits:
            best_sentence, best_hits = sentence, hits
    if not best_sentence:
        best_sentence = sentences(body)[0] if sentences(body) else body.strip()
    if len(best_sentence) > MAX_PASSAGE:
        best_sentence = best_sentence[: MAX_PASSAGE - 3].rstrip() + "..."
    return best_sentence


def answer_question(question, notes):
    """Find the note that fits the question best and return its best passage."""
    question_words = set(words(question))
    if not notes:
        return {"found": False, "answer": NO_NOTES, "note": None, "score": 0}
    if not question_words:
        return {"found": False, "answer": NO_MATCH, "note": None, "score": 0}

    best_note = None
    best_score = 0
    for note in notes:
        score = score_note(question_words, note)
        if score > best_score:
            best_note, best_score = note, score

    if best_note is None:
        return {"found": False, "answer": NO_MATCH, "note": None, "score": 0}

    passage = best_passage(question_words, best_note["body"])
    return {"found": True, "answer": passage, "note": best_note, "score": best_score}
