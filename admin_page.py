"""The admin page: log in, see what needs work, and change answers."""
import hmac
import os
import time

import streamlit as st

import faq_store
import feedback
import set_password

NEW = "Add a new question"
VIEWS = ["Needs attention", "Edit an answer", "All answers"]

if hasattr(time, "tzset"):  # the online server uses another time zone, so switch it to India time
    os.environ["TZ"] = "IST-5:30"
    time.tzset()


def online_password():
    """The password from Streamlit's Secrets box. Empty on a laptop, which uses the file."""
    try:
        return str(st.secrets.get("admin_password", ""))
    except FileNotFoundError:
        return ""


def password_is_correct(typed):
    secret = online_password()
    if secret:
        return hmac.compare_digest(typed.encode(), secret.encode())
    return set_password.is_correct(typed)


def show_login():
    st.title("Admin login")
    if not online_password() and not set_password.PASSWORD_PATH.exists():
        st.error("No admin password yet. On a laptop, run: python set_password.py. "
                 "Online, add admin_password in the app's Secrets.")
        return
    with st.form("login"):
        name = st.text_input("Your name (saved beside every change you make)", max_chars=60)
        password = st.text_input("Admin password", type="password")
        clicked = st.form_submit_button("Log in", type="primary")
    if not clicked:
        return
    if not name.strip():
        st.error("Please enter your name.")
    elif password_is_correct(password):
        st.session_state.admin_name = name.strip()
        st.rerun()
    else:
        time.sleep(1)  # slows down password guessing
        st.error("Wrong password. Please try again.")


def log_out():
    del st.session_state.admin_name


def open_editor(faq_id):
    st.session_state.view = "Edit an answer"
    st.session_state.choice = faq_id


def show_attention(faqs, votes):
    needs_work = sorted((f for f in faqs if votes[f["id"]][1]), key=lambda f: -votes[f["id"]][1])
    if not needs_work:
        st.write("No answer has a No vote since its latest update.")
        return
    st.write("Students marked these answers No since their latest update.")
    for faq in needs_work:
        yes, no = votes[faq["id"]]
        with st.container(border=True, horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
            with st.container(width="stretch", gap=None):
                st.markdown("**" + faq["id"] + "**")
                st.text(faq["question"])
                st.caption(f"{no} No, {yes} Yes")
            st.button("Edit", key="edit" + faq["id"], icon=":material/edit:", on_click=open_editor, args=(faq["id"],))


def show_editor(faqs):
    by_id = {faq["id"]: faq for faq in faqs}
    choice = st.selectbox("Question", [NEW, *by_id], key="choice",
                          format_func=lambda i: NEW if i == NEW else f"{i}: {by_id[i]['question']}")
    faq = by_id.get(choice, {})
    if faq:
        when = f"{faq['last_updated']:%d %b %Y, %I:%M %p}" if faq["last_updated"] else "not recorded"
        st.caption(f"Last updated by {faq['updated_by'] or 'unknown'} on {when}")
    with st.form("edit"):
        category = faq["category"] if faq else st.selectbox("Category", list(faq_store.CATEGORIES))
        question = st.text_input("Question in English", faq.get("question", ""), key="q" + choice)
        answer = st.text_area("Official answer", faq.get("answer", ""), key="a" + choice)
        source = st.text_input("Official document and section", faq.get("source_document", ""), key="s" + choice)
        others = st.text_area("Other ways to ask it, separated by |", faq.get("other_ways_to_ask", ""),
                              key="o" + choice, help="Add the Telugu and Telugu-English wordings students really use.")
        clicked = st.form_submit_button("Save", type="primary", icon=":material/save:")
    if not clicked:
        return
    if not all(text.strip() for text in (question, answer, source)):
        st.error("Fill in the question, the answer and the official document.")
        return
    try:
        saved_id = faq_store.save_faq(faq.get("id"), category, question.strip(), others.strip(),
                                      answer.strip(), source.strip(), st.session_state.admin_name)
    except PermissionError:
        st.error("The Excel file is open. Close it in Excel, then click Save again.")
        return
    st.session_state.saved_note = f"Saved {saved_id}. Students get the new answer from now on."
    st.rerun()


def show_all(faqs, votes):
    search = st.text_input("Search", placeholder="For example: hostel").strip().lower()
    rows = [{"ID": f["id"], "Question": f["question"], "Answer": f["answer"], "Updated by": f["updated_by"],
             "Last updated": f["last_updated"], "Yes": votes[f["id"]][0], "No": votes[f["id"]][1]}
            for f in faqs if search in (f["id"] + f["category"] + f["question"] + f["answer"]).lower()]
    if not rows:
        st.write("Nothing matches that search.")
        return
    st.dataframe(rows, hide_index=True, height=440, column_config={
        "Question": st.column_config.TextColumn(width="medium"),
        "Answer": st.column_config.TextColumn(width="medium"),
        "Last updated": st.column_config.DatetimeColumn(format="DD MMM YYYY, hh:mm A")})


def show():
    if "admin_name" not in st.session_state:
        show_login()
        return
    faqs = faq_store.load_faqs()
    votes = {f["id"]: feedback.count_votes(f["id"], since=f["last_updated"]) for f in faqs}
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.markdown("Logged in as **" + st.session_state.admin_name.replace("*", "") + "**", width="content")
        st.button("Log out", icon=":material/logout:", on_click=log_out)
    ready = sum(bool(f["question"] and f["answer"] and f["source_document"]) for f in faqs)
    one, two, three = st.columns(3)
    one.metric("Answers ready", f"{ready} of {len(faqs)}")
    two.metric("Yes votes since updates", sum(yes for yes, _ in votes.values()))
    three.metric("Answers needing attention", sum(no > 0 for _, no in votes.values()))
    if "saved_note" in st.session_state:
        st.success(st.session_state.pop("saved_note"))
    st.session_state.setdefault("view", VIEWS[0])
    view = st.segmented_control("View", VIEWS, key="view", required=True, label_visibility="collapsed")
    if view == VIEWS[0]:
        show_attention(faqs, votes)
    elif view == VIEWS[1]:
        show_editor(faqs)
    else:
        show_all(faqs, votes)
