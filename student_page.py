"""The chat page for students. No login, and questions are never saved to a file."""
import streamlit as st

import faq_store
import feedback
from matcher import find_matches
from privacy import has_private_details

FALLBACK = "Please contact the office."
PRIVATE = ("That looks like it has personal details, so I did not use or save it. "
           "Please ask again without them.")
ICONS = {"Fees": ":material/payments:", "Timetable": ":material/calendar_month:",
         "Certificates": ":material/workspace_premium:", "Hostel": ":material/bed:"}


@st.cache_data(show_spinner=False, max_entries=1)
def finished_faqs(file_time):
    """Rows that are ready for students. Read again only when the Excel file changes."""
    return [f for f in faq_store.load_faqs() if f["question"] and f["answer"] and f["source_document"]]


def answer_message(faq):
    return {"role": "bot", "text": faq["answer"], "source": faq["source_document"],
            "updated": faq["last_updated"], "faq_id": faq["id"], "vote": None}


def reply_to(question):
    if has_private_details(question):
        return {"role": "office", "text": PRIVATE}
    faq, suggestions, score = find_matches(question)
    # For testing: shows the result in the terminal, never the question itself
    print(f"match={faq['id'] if faq else 'none'} suggestions={len(suggestions)} score={score:.2f}")
    if faq:
        return answer_message(faq)
    if suggestions:
        return {"role": "office", "text": FALLBACK + " Or did you mean one of these?",
                "suggestions": suggestions}
    return {"role": "office", "text": FALLBACK}


def ask_saved(faq):
    """The student tapped a question from a topic list."""
    st.session_state.messages += [{"role": "user", "text": faq["question"]}, answer_message(faq)]
    st.session_state.topic = None


def choose(message, faq):
    """The student tapped a suggestion."""
    message.pop("suggestions")
    message["text"] = "You chose: " + faq["question"]
    st.session_state.messages.append(answer_message(faq))


def vote(message, helpful):
    if message["vote"] is None:
        feedback.save_vote(message["faq_id"], helpful)
        message["vote"] = helpful


def pick_topic(name):
    st.session_state.topic = None if st.session_state.topic == name else name


def clear_chat():
    st.session_state.messages = []
    st.session_state.topic = None


def show_message(number, message):
    with st.container(key=f"{message['role']}_{number}", gap="small"):
        st.text(message["text"])
        if message.get("suggestions"):
            with st.container(key=f"maybe_{number}", gap="small"):
                for faq in message["suggestions"]:
                    st.button(faq["question"], key=f"choose{number}{faq['id']}", width="stretch",
                              on_click=choose, args=(message, faq))
        if "faq_id" not in message:
            return
        updated = f" · Updated {message['updated']:%d %b %Y}" if message["updated"] else ""
        st.caption(f":material/description: Source: {message['source']}{updated}")
        if message["vote"] is None:
            with st.container(horizontal=True, vertical_alignment="center"):
                st.markdown("Was this helpful?", width="content")
                st.button("Yes", key=f"yes{number}", icon=":material/thumb_up:", on_click=vote, args=(message, True))
                st.button("No", key=f"no{number}", icon=":material/thumb_down:", on_click=vote, args=(message, False))
        else:
            st.caption("Thank you for your feedback." if message["vote"] else "Thank you. " + FALLBACK)


def show_topics(faqs):
    chosen = st.session_state.topic
    with st.container(key="topics"):
        for column, (name, icon) in zip(st.columns(4), ICONS.items()):
            column.button(name, key="topic_" + name, icon=icon, width="stretch",
                          type="primary" if name == chosen else "secondary",
                          on_click=pick_topic, args=(name,))
    if chosen:
        with st.container(key="list_questions", gap="small"):
            columns = st.columns(2)
            for number, faq in enumerate(f for f in faqs if f["category"] == chosen):
                columns[number % 2].button(faq["question"], key="ask" + faq["id"], width="stretch",
                                           on_click=ask_saved, args=(faq,))


def show():
    messages = st.session_state.setdefault("messages", [])
    st.session_state.setdefault("topic", None)
    faqs = finished_faqs(faq_store.FAQ_PATH.stat().st_mtime_ns)
    question = st.chat_input("Type here: fees eppudu kattali?", max_chars=300)
    if question and question.strip():
        hidden = has_private_details(question)
        messages.append({"role": "user", "text": "(message hidden)" if hidden else question})
        with st.spinner("Finding the answer"):
            messages.append(reply_to(question))
        st.session_state.topic = None

    if not messages:
        st.title("What do you want to know?")
        st.write("Pick a topic, or type your own question in English, Telugu or a mix.")
    for number, message in enumerate(messages):
        show_message(number, message)
    show_topics(faqs)
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.caption(":material/lock: Do not type Aadhaar numbers, passwords or other personal details.", width="content")
        if messages:
            st.button("Clear chat", type="tertiary", icon=":material/delete:", on_click=clear_chat)
