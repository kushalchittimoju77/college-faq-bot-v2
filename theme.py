"""The look of the website. Main colours are in .streamlit/config.toml."""
import streamlit as st

CSS = """
<style>
.block-container {max-width: 900px; padding-top: 1.5rem; padding-bottom: 2rem;}
h1 {font-size: 2.6rem !important; line-height: 1.08 !important; font-weight: 700 !important; letter-spacing: 0 !important;}
h2, h3 {letter-spacing: 0 !important;}
button {min-height: 44px;}
[data-testid="stHeader"] {background: transparent;}

/* top bar */
.st-key-topbar {background: #7A1232; padding: 10px 18px; border-radius: 12px;}
.st-key-topbar p {color: #fff; font-weight: 600; font-size: 1.15rem;}
.st-key-topbar button {background: transparent; border: 1px solid #D79AAC;}
.st-key-topbar button:hover {background: #96284A; border-color: #fff;}
.st-key-topbar button p {font-size: 1rem; font-weight: 500;}
.st-key-topbar button span {color: #fff;}

[data-testid="stBottomBlockContainer"] {max-width: 900px; padding-left: 1rem; padding-right: 1rem; padding-bottom: 1.5rem;}
[data-testid="stCaptionContainer"] {opacity: 1;}
[data-testid="stCaptionContainer"] * {color: #6B4350; opacity: 1;}
button p {position: relative; top: 2px;}

/* role buttons */
.st-key-role_student button, .st-key-role_admin button {min-height: 104px; border-radius: 14px;}
.st-key-role_student button p, .st-key-role_admin button p {font-size: 1.5rem; font-weight: 600;}

/* topic buttons */
.st-key-topics button {min-height: 64px; background: #F8EEF1; border-color: #F8EEF1;}
.st-key-topics button:hover {border-color: #7A1232;}
.st-key-topics button[data-testid="stBaseButton-primary"] {background: #7A1232;}
[class*="st-key-list_"] button, [class*="st-key-maybe_"] button {justify-content: flex-start; text-align: left; height: auto;}
[class*="st-key-list_"] button > div, [class*="st-key-maybe_"] button > div {justify-content: flex-start;}

.st-key-topics [data-testid="stHorizontalBlock"] {gap: .75rem;}

/* chat */
[class*="st-key-user_"] {width: fit-content; max-width: 80%; margin-left: auto; background: #7A1232; padding: 10px 16px; border-radius: 16px 16px 4px 16px;}
[class*="st-key-user_"] * {color: #fff !important;}
[class*="st-key-bot_"] {max-width: 88%; background: #F8EEF1; padding: 14px 18px; border-radius: 16px 16px 16px 4px;}
[class*="st-key-office_"] {max-width: 88%; background: #FFF1CF; padding: 14px 18px; border-radius: 16px 16px 16px 4px;}
[class*="st-key-user_"] [data-testid="stText"], [class*="st-key-bot_"] [data-testid="stText"], [class*="st-key-office_"] [data-testid="stText"] {
  font-family: inherit; font-size: 1.05rem; white-space: pre-wrap; overflow-wrap: anywhere;}
[class*="st-key-bot_"] [data-testid="stCaptionContainer"] p {color: #6B4350; font-size: .92rem;}

/* admin numbers */
[data-testid="stMetric"] {background: #F8EEF1; padding: 14px 18px; border-radius: 12px;}
[data-testid="stMetricValue"] {font-weight: 700; color: #7A1232;}

@media (max-width: 640px) {
.st-key-topics [data-testid="stColumn"] {min-width: calc(50% - .5rem) !important; flex: 1 1 calc(50% - .5rem) !important;}
.st-key-list_questions [data-testid="stHorizontalBlock"] {gap: .75rem;}
.st-key-topbar p {font-size: 1rem;}
h1 {font-size: 2rem !important;} [class*="st-key-user_"], [class*="st-key-bot_"], [class*="st-key-office_"] {max-width: 96%;}}
</style>
"""


# The welcome page only: dark background that reaches every edge, white words
WELCOME_CSS = """
<style>
.stApp {background: linear-gradient(#3D0A1C, #7A1232);}
.block-container {max-width: 1180px; padding-top: max(2rem, calc(50vh - 260px));}
h1, [data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] * {color: #fff !important;}
h1 {font-size: 3.4rem !important;}
[data-testid="stImage"] img {border-radius: 18px;}
.st-key-start button, .st-key-role_student button {background: #FFC247; border-color: #FFC247;}
.st-key-start button:hover, .st-key-role_student button:hover {background: #FFD480; border-color: #FFD480;}
.st-key-start button *, .st-key-role_student button * {color: #2A0E18 !important;}
.st-key-start button {padding: 0 28px; min-height: 52px;}
.st-key-role_admin button {background: transparent; border: 2px solid #D79AAC;}
.st-key-role_admin button:hover {border-color: #fff;}
.st-key-role_admin button * {color: #fff !important;}
@media (max-width: 640px) {
  h1 {font-size: 2.2rem !important;}
  .block-container {padding-top: 1.5rem;}
  .stMain [data-testid="stHorizontalBlock"] {gap: 1rem;}
  [data-testid="stImage"] img {height: 230px; object-fit: cover;}
  .st-key-role_student button, .st-key-role_admin button {min-height: 76px;}
}
</style>
"""


def apply(welcome=False):
    st.html(CSS)
    if welcome:
        st.html(WELCOME_CSS)


def top_bar(title, on_back):
    with st.container(key="topbar", horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.markdown(title, width="content")
        st.button("Back to start", icon=":material/arrow_back:", on_click=on_back)
