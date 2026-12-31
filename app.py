from datetime import datetime
from pathlib import Path

import streamlit as st

from auth import USERS, login
from rag import stream_answer
from search import post_filter_hits, pre_filter_hits

AVATARS = Path(__file__).parent / "assets" / "avatars"
state = st.session_state

st.set_page_config(page_title="Case file search", layout="wide")
state.setdefault("log", [])
state.setdefault("user", None)


def log(message):
    state.log.append(f"{datetime.now():%H:%M:%S}  {message}")


def avatar(name):
    for ext in ("png", "jpg", "jpeg", "webp"):
        path = AVATARS / f"{name}.{ext}"
        if path.exists():
            return str(path)


def sign_in(name, wrong):
    # Clear the last person's results before anything else.
    state.user = state.result = None
    password = "wrong-password" if wrong else USERS[name][1]
    log(f"LOGIN username={name} password={password}")
    if login(name, password):
        state.user = name
        log(f"LOGIN ok, SpiceDB subject is user:{name}")
        log("zed permission lookup-resources case_file view "
            f"user:{name} --endpoint localhost:50051 --token devkey --insecure")
    else:
        log("LOGIN rejected, nothing sent to SpiceDB")


st.title("Case file search")
main, logs = st.columns([3, 2], gap="large")

with main:
    wrong = st.checkbox("Try a wrong password")
    for column, (name, (label, _)) in zip(st.columns(4), USERS.items()):
        with column:
            if avatar(name):
                st.image(avatar(name), width=120)
            else:
                st.markdown(f"## {label[0]}")
            st.button(label, key=name, on_click=sign_in, args=(name, wrong),
                      type="primary" if state.user == name else "secondary",
                      width="stretch")

    if not state.user:
        st.info("Choose a person to sign in as them.")
    else:
        st.subheader(f"Signed in as {USERS[state.user][0]}")
        use_llm = st.toggle("Use LLM")
        method = st.radio("Permission filter", ["Pre-filter", "Post-filter"],
                          horizontal=True)
        with st.form("search"):
            question = st.text_input("Question", "What is the land worth?")
            asked = st.form_submit_button("Search")
        if asked and question.strip():
            state.result = None
            search = (pre_filter_hits if method == "Pre-filter"
                      else post_filter_hits)
            try:
                hits = search(state.user, question, log=log)
            except Exception as error:  # fail closed: no results
                log(f"ERROR {error}")
                st.error("Search failed. Check SpiceDB and Qdrant are running "
                         "and seeded. Details are in the log.")
                st.stop()
            answer = None
            if use_llm and hits:
                try:
                    answer = st.write_stream(
                        stream_answer(question, hits, log))
                except Exception as error:
                    log(f"ERROR {error}")
                    st.error("Ollama failed. Check it is running and the model "
                             "is pulled. Permitted files are listed below.")
            state.result = (hits, answer)
        elif state.get("result") and state.result[1]:
            st.write(state.result[1])
        if state.get("result") is not None:
            hits = state.result[0]
            if not hits:
                st.warning("No files you can view match this question.")
            for h in hits:
                with st.container(border=True):
                    st.markdown(f"**{h.payload['doc_id']}** (score {h.score:.2f})")
                    st.write(h.payload["text"])

with logs:
    st.subheader("Log")
    st.caption("Demo only: passwords and the SpiceDB key are shown in clear.")
    st.button("Clear log", on_click=state.log.clear)
    with st.container(height=600):
        st.code("\n".join(state.log) or "Nothing sent yet.",
                language=None, wrap_lines=True)
