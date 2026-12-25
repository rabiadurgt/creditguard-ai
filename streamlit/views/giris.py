import streamlit as st

import api_client
from ui import session

st.title("🔑 Sign In")
st.caption("You can try the app without signing in. An account is only for saving your results.")

message = st.session_state.pop("login_message", None)
if message:
    st.info(message)

_, center, _ = st.columns([1, 2, 1])

with center:

    login_tab, register_tab = st.tabs(["Sign in", "Create account"])

    with login_tab:
        with st.form("login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button(
                "Sign in", type="primary", use_container_width=True)

        if submitted:
            if not email or not password:
                st.warning("Enter your email and password.")
            else:
                session.start(session.call(api_client.login, email, password)["token"])
                st.rerun()

    with register_tab:
        with st.form("register"):
            full_name = st.text_input("Full name")
            new_email = st.text_input("Email", key="new_email")
            new_password = st.text_input(
                "Password", type="password", key="new_password",
                help="At least 8 characters.")
            repeat = st.text_input("Repeat password", type="password")
            created = st.form_submit_button(
                "Create account", type="primary", use_container_width=True)

        if created:
            if len(full_name.strip()) < 2 or not new_email:
                st.warning("Enter your full name and email.")
            elif len(new_password) < 8:
                st.warning("The password must be at least 8 characters.")
            elif new_password != repeat:
                st.warning("The passwords do not match.")
            else:
                session.call(api_client.register, full_name, new_email, new_password)
                session.start(
                    session.call(api_client.login, new_email, new_password)["token"])
                st.rerun()
