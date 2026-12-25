import streamlit as st

import api_client
from styles import load_css
from ui import session

st.set_page_config(page_title="CreditGuard AI", page_icon="🏦", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

user = session.user()

pages = [
    st.Page("views/ana_sayfa.py", title="Home", icon="🏠", default=True),
    st.Page("views/degerlendirme.py", title="Credit Assessment", icon="📝",
            url_path="assessment"),
    st.Page("views/simulator.py", title="Credit Simulator", icon="📈"),
]
if user:
    pages.append(st.Page("views/kayitli_sonuclar.py", title="My Saved Results", icon="📂",
                         url_path="saved-results"))
else:
    pages.append(st.Page("views/giris.py", title="Sign In", icon="🔑",
                         url_path="sign-in"))

page = st.navigation(pages)
if page.title != "Credit Assessment":
    # Simülatörden forma giden kişi başka sayfaya geçti
    st.session_state.pop("back_to_simulator", None)

if user:
    st.sidebar.caption(f"👤 {user['full_name']}")
    if st.sidebar.button("Sign out", use_container_width=True):
        try:
            api_client.logout()
        except api_client.ApiError:
            pass  # Servis kapalı olsa da bu ekrandaki oturum kapanır
        session.end("You have signed out.")
        st.rerun()

    # Giriş yapmadan önce alınan sonuca geri dön
    if st.session_state.pop("just_logged_in", False) and st.session_state.get("result"):
        st.switch_page("views/degerlendirme.py")

page.run()
