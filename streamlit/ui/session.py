import streamlit as st

import api_client


def user():
    return st.session_state.get("user")


def start(token):
    st.session_state["token"] = token
    st.session_state["user"] = api_client.me()
    st.session_state["just_logged_in"] = True


def end(message=None):
    """Oturumla birlikte kişiye ait tüm bilgileri ekrandan ve bellekten siler."""
    st.session_state.clear()
    if message:
        st.session_state["login_message"] = message


def call(function, *args):
    """API'yi çağırır. Hata olursa mesajı gösterir ve sayfayı durdurur."""
    try:
        return function(*args)
    except api_client.SessionExpired as error:
        end(str(error))
        st.rerun()
    except api_client.ApiError as error:
        st.error(str(error))
        st.stop()


def require():
    """Sayfayı girişe bağlar."""
    if user() is None:
        st.warning("Please sign in to see this page.")
        st.stop()
