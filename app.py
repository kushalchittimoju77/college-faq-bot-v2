"""Starts the website. Run with: python -m streamlit run app.py"""
import time
from pathlib import Path

import streamlit as st

import admin_page
import student_page
import theme

PICTURE = str(Path(__file__).parent / "assets" / "office.svg")

st.set_page_config(page_title="College FAQ Chatbot", page_icon=":material/school:")
page = st.session_state.setdefault("page", "splash")
theme.apply(welcome=page in ("splash", "choose"))


def go_to(name):
    st.session_state.page = name


def go_to_start():
    go_to("choose")


if page in ("splash", "choose"):
    picture, words = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    picture.image(PICTURE, width="stretch")
    with words:
        if page == "splash":
            st.title("Welcome to the College FAQ Chatbot")
            st.write("Fees, timetable, certificates and hostel rules, answered at any hour.")
            st.button("Start", key="start", type="primary", icon=":material/arrow_forward:", on_click=go_to_start)
        else:
            st.title("Who are you?")
            st.button("Student", key="role_student", type="primary", icon=":material/chat:",
                      width="stretch", on_click=go_to, args=("student",))
            st.caption("Ask a question. No login needed.")
            st.button("Admin", key="role_admin", icon=":material/edit_note:",
                      width="stretch", on_click=go_to, args=("admin",))
            st.caption("Update the answers. Password needed.")
    if page == "splash":
        time.sleep(2)
        go_to_start()
        st.rerun()
elif page == "student":
    theme.top_bar("College FAQ Chatbot", go_to_start)
    student_page.show()
else:
    theme.top_bar("Admin", go_to_start)
    admin_page.show()
