import streamlit as st
import os
import pypdf

from utils.ai_helper import get_nitro_clue, verify_answer_from_bank

st.set_page_config(page_title="Nitro Buddy", layout="wide")

# ---------------------------
# SESSION STATE
# ---------------------------
if "history" not in st.session_state:
    st.session_state.history = []

if "attempt" not in st.session_state:
    st.session_state.attempt = 0

if "lesson_text" not in st.session_state:
    st.session_state.lesson_text = ""

# ---------------------------
# SIDEBAR (Teacher)
# ---------------------------
with st.sidebar:
    st.title("👩‍🏫 Teacher Zone")

    f = st.file_uploader("Upload PDF", type="pdf")

    if f and st.button("Initialize"):
        reader = pypdf.PdfReader(f)

        pages_text = []
        for p in reader.pages[:15]:  # smaller = faster
            try:
                pages_text.append(p.extract_text() or "")
            except:
                pass

        st.session_state.lesson_text = " ".join(pages_text)
        st.success("✅ Book loaded!")

# ---------------------------
# MAIN UI
# ---------------------------
st.title("🚀 Study Buddy: Nitro")
st.caption("⚡ Smart mode (works even without API)")

if st.session_state.lesson_text:

    q = st.text_input("📡 Question:")
    a = st.text_input("✍️ Your Guess:")

    col1, col2, col3 = st.columns(3)

    # ---------------------------
    # GET CLUE
    # ---------------------------
    with col1:
        if st.button("🔍 Get a Clue", disabled=st.session_state.attempt >= 7):
            if q:
                st.session_state.attempt += 1

                with st.spinner("🤖 Thinking..."):
                    res = get_nitro_clue(
                        q,
                        st.session_state.attempt,
                        st.session_state.lesson_text,
                    )

                st.session_state.history.append(
                    f"Clue {st.session_state.attempt}: {res}"
                )
                st.success("Clue ready!")

    # ---------------------------
    # VERIFY
    # ---------------------------
    with col2:
        if st.button("🎯 Verify"):
            if q and a:
                msg = verify_answer_from_bank(q, a)

                if "CORRECT" in msg:
                    st.success(msg)
                    st.balloons()
                else:
                    st.error(msg)

    # ---------------------------
    # RESET
    # ---------------------------
    with col3:
        if st.button("🔄 Reset"):
            st.session_state.attempt = 0
            st.session_state.history = []
            st.success("Reset done!")

    # ---------------------------
    # FAIL CONDITION
    # ---------------------------
    if st.session_state.attempt >= 7:
        ans = verify_answer_from_bank(q, "REVEAL_SECRET")
        st.error(f"🚨 FAILED: The answer was **{str(ans).upper()}**")

    # ---------------------------
    # HISTORY
    # ---------------------------
    st.subheader("💬 Clues")

    for m in reversed(st.session_state.history):
        st.info(m)

else:
    st.warning("⬅️ Upload and initialize a PDF first!")