import logging
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import streamlit as st

# Make the project's module folders importable.
ROOT = Path(__file__).resolve().parents[2]
folders = [ROOT, ROOT / "src", ROOT / "data"]
folders += [p.parent for p in ROOT.rglob("conversation_manager.py")
            if ".venv" not in p.parts]
sys.path[:0] = [str(f) for f in folders if str(f) not in sys.path]

from google.genai import errors

from confirmation import confirm_expenses
from conversation_manager import start_conversation
from database import initialize_database, save_confirmed_expenses
from validator import validate_extraction

RECEIPTS = ROOT / "receipts"

st.set_page_config(page_title="Expense Chat", page_icon="💬", layout="wide")
st.title("💬 Expense Assistant")

try:
    from extractor import extract_expenses
    initialize_database()
except Exception:
    logging.exception("Startup failed")
    st.error("The app is not set up correctly (check GEMINI_API_KEY). Tell the AI team.")
    st.stop()

state = st.session_state
state.setdefault("messages", [])
state.setdefault("conversation_state", None)  # expenses waiting for confirmation
state.setdefault("submission_id", None)
state.setdefault("technician_id", "")
state.setdefault("batch", None)    # texts and images of the unsaved submission
state.setdefault("failed", None)   # last message that failed, for "Try again"


def reply(text):
    state.messages.append({"role": "assistant", "text": text, "images": []})


def reset():
    state.conversation_state = state.batch = state.failed = None


def read_receipts(text, images):
    """Calls the extractor, using temporary files for the uploaded images."""
    with TemporaryDirectory() as folder:
        paths = []
        for i, (name, data) in enumerate(images):
            path = Path(folder) / f"{i}{Path(name).suffix.lower()}"
            path.write_bytes(data)
            paths.append(str(path))
        return extract_expenses(message=text or None, image_path=paths or None)


def process(text, images):
    state.failed = None
    old = state.batch or {"texts": [], "images": []}
    batch = {"texts": old["texts"] + ([text] if text else []),
             "images": old["images"] + images}
    try:
        with st.spinner("Reading..."):
            result = read_receipts("\n".join(batch["texts"]), batch["images"])
            report = validate_extraction(result)
    except Exception as error:
        logging.exception("Extraction failed")
        state.failed = (text, images)
        if isinstance(error, errors.APIError) and error.code == 429:
            why = "The AI service is over its limit. Wait a minute."
        elif isinstance(error, errors.APIError) and error.code < 500:
            why = f"The AI service rejected the request (error {error.code}). Tell the AI team."
        else:
            why = "The AI service did not give an answer."
        reply(f"⚠️ **NOT saved.** {why}")
        return

    # The model can be unsure even when it filled in an amount, so check both.
    if result.needs_clarification or report.clarification_required:
        question = result.clarification_question or " ".join(
            r.clarification_question for r in report.clarification_required
        ) or "What was the exact amount?"
        batch["texts"].append(f"(You asked: {question})")
        state.batch, state.conversation_state = batch, None
        reply(f"❓ {question}\n\n**Nothing is saved yet.**")
    elif not report.ready_expenses:
        reply("No expense was found, so nothing was added. Please give more details.")
    else:
        state.batch = batch
        state.conversation_state = start_conversation(report)
        state.submission_id = str(uuid4())
        reply("Please check the expenses below, then press **Confirm and save**.")


def save():
    try:
        expenses = confirm_expenses(state.conversation_state, confirmed=True)
        images = state.batch["images"]
        if images:
            RECEIPTS.mkdir(exist_ok=True)
        # The file name starts with the submission id, linking it to the rows.
        for i, (name, data) in enumerate(images):
            (RECEIPTS / f"{state.submission_id}_{i}{Path(name).suffix.lower()}").write_bytes(data)
        save_confirmed_expenses(
            expenses=expenses,
            submission_id=state.submission_id,
            technician_id=state.technician_id.strip(),
            source_type="image" if images else "text",
        )
    except Exception:
        logging.exception("Saving failed")
        reply("⚠️ **NOT saved.** Press Confirm and save again. If it repeats, tell the AI team.")
        return
    reply(f"✅ Saved {len(expenses)} expense(s).")
    reset()


# Keep the name when the user switches pages.
state._name = state.technician_id
st.sidebar.text_input("Your name or ID", key="_name",
                      on_change=lambda: state.update(technician_id=state._name))
name_missing = not state.technician_id.strip()

for msg in state.messages:
    with st.chat_message(msg["role"]):
        if msg["text"]:
            st.markdown(msg["text"])
        for name, data in msg["images"]:
            st.image(data, caption=name, width=250)

if name_missing:
    st.info("Enter your name or ID in the sidebar to start.")

if state.conversation_state:
    st.table([{"Amount": f"{e.amount:,.2f}", "Currency": e.currency,
               "Category": e.category, "Description": e.description,
               "Date": str(e.expense_date or "-")}
              for e in state.conversation_state.ready_expenses])
    if st.button("Confirm and save", type="primary", disabled=name_missing):
        save()
        st.rerun()

if state.failed and st.button("Try again"):
    process(*state.failed)
    st.rerun()

if (state.batch or state.failed) and st.button("Cancel"):
    reset()
    reply("Cancelled. Nothing was saved.")
    st.rerun()

sent = st.chat_input("Write what you paid, or attach a receipt",
                     accept_file="multiple",
                     file_type=["jpg", "jpeg", "png", "webp"],
                     disabled=name_missing)
if sent:
    text = sent.text.strip()
    images = [(f.name, f.getvalue()) for f in sent.files]
    state.messages.append({"role": "user", "text": text, "images": images})
    with st.chat_message("user"):
        st.markdown(text or "📷 Receipt")
    process(text, images)
    st.rerun()
