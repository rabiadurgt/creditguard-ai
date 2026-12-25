import streamlit as st

STEPS = [
    ("Enter your details", "A short form, no technical knowledge needed."),
    ("See the result", "Positive, Borderline or Negative, with the reasons."),
    ("Change it and try again", "See how the amount or installment changes the result."),
]

st.markdown(
    '<div class="home-intro"><span>🏦 CreditGuard AI</span>'
    "<h1>How would your loan application be assessed?</h1>"
    "<p>See the result, the reasons and what would improve it, in seconds.</p></div>",
    unsafe_allow_html=True)

_, start, simulator, _ = st.columns([1, 1.3, 1.3, 1])
if start.button("Try it now", type="primary", use_container_width=True):
    st.switch_page("views/degerlendirme.py")
if simulator.button("📈 Open simulator", use_container_width=True):
    st.switch_page("views/simulator.py")

st.markdown(
    '<div class="home-steps">'
    + "".join(
        f"<div><i>{number}</i><b>{title}</b><p>{text}</p></div>"
        for number, (title, text) in enumerate(STEPS, start=1))
    + "</div>",
    unsafe_allow_html=True)
st.markdown(
    '<p class="home-note">No sign-in needed. Nothing is saved unless you ask.<br>'
    "This is a demo project, not a bank. The result is not a real credit "
    "decision.</p>",
    unsafe_allow_html=True)
