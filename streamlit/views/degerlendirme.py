import streamlit as st

import api_client
from ui import session
from ui.applicant_form import find_errors, render_applicant_form
from ui.labels import decision, money, percent
from ui.result_view import suggestion_condition
from ui.saved_result import show_result
from ui.top_tabs import render_top_tabs

state = st.session_state


def evaluate(payload, compare=False):
    """Değerlendirir ve sonuç ekranını açar. compare: önceki sonuçla karşılaştır."""
    with st.spinner("Assessing..."):
        result = session.call(api_client.evaluate, payload)

    state["previous"] = (state["result"], state["last_payload"]) if compare else None
    state["result"] = result
    state["last_payload"] = payload
    state["saved"] = False
    state["scroll_to_result"] = True
    state["active_tab"] = "result"
    # Formu ve yeniden deneme alanlarını yeni değerlerle aç
    state["form_version"] = state.get("form_version", 0) + 1
    if state.pop("back_to_simulator", False):
        st.switch_page("views/simulator.py")
    st.rerun()


def retry(changes):
    payload = {**state["last_payload"], **changes}
    errors = find_errors(payload)
    for error in errors:
        st.warning(error)
    if not errors:
        evaluate(payload, compare=True)


def form_tab():
    if state.get("back_to_simulator"):
        st.info("Once you enter your details and assess them, the simulator opens with your data.")
    submitted, payload, missing = render_applicant_form()
    if not submitted:
        return
    if missing:
        st.warning("Please fill in: " + ", ".join(missing))
        return
    errors = find_errors(payload)
    for error in errors:
        st.warning(error)
    if not errors:
        evaluate(payload)


def show_previous():
    if not state.get("previous"):
        return
    result, payload = state["previous"]
    st.caption(
        f"Previous try: {money(payload['credit_amount'])} loan, "
        f"{money(payload['monthly_payment'])} installment → "
        f"{decision(result['decision']['status'])}, "
        f"risk score {percent(result['audit']['decision_score'])}"
    )


def show_suggestions(result, payload):
    st.markdown("##### What would improve the result?")
    if not result["suggestions"]:
        st.markdown(
            "None of the changes tried within the legal loan term clearly "
            "improves this result.")

    for suggestion in result["suggestions"]:
        text, outcome, button = st.columns([5, 2, 1.4], vertical_alignment="center")
        text.markdown(suggestion_condition(suggestion, payload))
        status = suggestion["decision"]
        outcome.markdown(
            f'<span class="sr-chip sr-{status}">{decision(status)} · '
            f'risk {percent(suggestion["risk_score"])}</span>', unsafe_allow_html=True)
        if suggestion["kind"] in ("credit", "payment", "both"):
            if button.button("Try this", key=f"try_{suggestion['kind']}",
                             use_container_width=True):
                retry(suggestion["changes"])


def show_retry(result, payload):
    st.markdown("##### Try a different amount or installment")
    version = state.get("form_version", 0)
    c1, c2, c3 = st.columns([2, 2, 1.4], vertical_alignment="bottom")
    credit = c1.number_input(
        "Loan amount (TL)", min_value=1, step=1000,
        value=int(payload["credit_amount"]), key=f"retry_credit_{version}")
    payment = c2.number_input(
        "Monthly installment (TL)", min_value=1, step=500,
        value=int(payload["monthly_payment"]), key=f"retry_payment_{version}")
    if result["term"]["over_limit"]:
        st.caption(
            f"⚠️ To stay within the legal loan term for {money(payload['credit_amount'])}, "
            f"the installment must be above {money(result['term']['min_payment'])}. "
            "This warning does not change the result.")
    if c3.button("Assess again", type="primary", use_container_width=True):
        retry({"credit_amount": credit, "monthly_payment": payment})


def show_actions(payload):
    c1, c2 = st.columns(2)
    if c1.button("📈 Open in simulator", use_container_width=True):
        st.switch_page("views/simulator.py")

    if state.get("saved"):
        if c2.button("✅ Saved, open my results", use_container_width=True):
            st.switch_page("views/kayitli_sonuclar.py")
    elif session.user():
        if c2.button("💾 Save this result", use_container_width=True):
            session.call(api_client.save_application, payload)
            state["saved"] = True
            st.rerun()
    elif c2.button("🔑 Sign in to save", use_container_width=True,
                   help="This result stays here while you sign in."):
        st.switch_page("views/giris.py")


def scroll_to_result():
    """Yeni değerlendirmeden sonra sayfayı bir kez sonucun başına kaydırır."""
    if not state.pop("scroll_to_result", False):
        return
    # Sürüm numarası, aynı değerlerle yeniden basılınca da betiği çalıştırır
    st.html(
        f"""<script>
        // Assessment {state["form_version"]}
        setTimeout(() => {{
            const result = document.querySelector(".st-key-result_top");
            if (!result) return;
            result.style.scrollMarginTop = "80px";
            result.scrollIntoView({{behavior: "smooth", block: "start"}});
        }}, 150);
        </script>""",
        unsafe_allow_javascript=True)


def result_tab():
    if not state.get("result"):
        st.info("No result yet. Enter your details first.")
        return
    result, payload = state["result"], state["last_payload"]

    with st.container(border=True, key="result_top"):
        show_previous()
        show_result(result, payload)
    with st.container(border=True, key="next_steps"):
        if result["decision"]["status"] != "APPROVE":
            show_suggestions(result, payload)
        show_retry(result, payload)
        show_actions(payload)
    scroll_to_result()


st.title("📝 Credit Assessment")
st.caption("The result is for information only. It is not a real credit decision.")

if render_top_tabs() == "input":
    form_tab()
else:
    result_tab()
