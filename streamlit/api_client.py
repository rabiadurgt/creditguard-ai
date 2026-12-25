import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"


class ApiError(Exception):
    """Kullanıcıya gösterilebilecek bir hata."""


class SessionExpired(ApiError):
    """Oturum süresi dolmuş."""


def _request(method, path, **kwargs):

    token = st.session_state.get("token")
    headers = {"Authorization": f"Bearer {token}"} if token else {}

    try:
        response = requests.request(
            method, API_URL + path, headers=headers, timeout=60, **kwargs
        )
    except requests.RequestException:
        raise ApiError(
            "The service could not be reached. Please try again in a moment."
        ) from None

    if response.ok:
        return response.json() if response.content else None

    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None

    if response.status_code == 401 and token:
        raise SessionExpired("Your session has expired. Please sign in again.")

    if isinstance(detail, str):
        raise ApiError(detail)

    if response.status_code == 422:
        raise ApiError("Some of the information is not valid. Please check it.")

    raise ApiError("Something went wrong. Please try again.")


def login(email, password):
    return _request("POST", "/auth/login", json={"email": email, "password": password})


def register(full_name, email, password):
    return _request("POST", "/auth/register", json={
        "full_name": full_name, "email": email, "password": password})


def logout():
    return _request("POST", "/auth/logout")


def me():
    return _request("GET", "/auth/me")


def evaluate(payload):
    """Kaydetmeden değerlendirir. Giriş gerekmez."""
    return _request("POST", "/predict", json=payload)


def simulate(payload):
    return _request("POST", "/simulate", json=payload)


def save_application(payload):
    return _request("POST", "/applications", json=payload)


def my_applications():
    return _request("GET", "/applications")
