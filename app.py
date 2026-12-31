import streamlit as st

st.set_page_config(
    page_title="Hala Expense Tracker",
    page_icon="💰",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_state" not in st.session_state:
    st.session_state.conversation_state = None


def home():
    st.title("💰 Hala Expense Tracker")
    st.caption("AI-powered expense tracking for technicians")

    st.markdown("""
    Welcome! You can describe your expenses, upload receipt images,
    or do both. The AI will extract the expense information for you.
    """)

    st.info("Use the Chat page to submit and review expenses.")


# Streamlit does not find pages in pages/pages/ by itself, so list them here.
st.navigation([
    st.Page(home, title="Home", default=True),
    st.Page("pages/pages/1_Chat.py", title="Chat"),
    st.Page("pages/pages/2_Saved_expenses.py", title="Saved expenses"),
]).run()
