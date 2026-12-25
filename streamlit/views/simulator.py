import plotly.graph_objects as go
import streamlit as st

import api_client
from ui import session
from ui.labels import DECISION_LABELS, date, money, percent
from ui.result_view import badge, card, term_text

# Karar sınırları: src/config/limits.py
ZONES = [
    ("APPROVE", 0.0, 0.10, "#0aac23"),
    ("REVIEW", 0.10, 0.25, "#fbb315"),
    ("REJECT", 0.25, 1.0, "#dc3c3d"),
]
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"

EXAMPLE = {
    "monthly_income": 48000, "credit_amount": 200000, "monthly_payment": 9000,
    "age": 27, "education": "higher", "marital_status": "single",
    "household_size": 1, "children": 0,
    "employment_status": "employed", "employment_years": 2,
    "housing": "rented", "owns_home": False, "owns_car": False,
    "active_loans": 1, "installments_12m": 12, "late_installments_12m": 1,
}
EXAMPLE_TEXT = (
    "27 years old, university graduate, 2 years in the job, renting. "
    "Has one loan and paid one of the last 12 installments late."
)


def slider(label, value, low, high, step, key):
    return st.slider(
        label, min_value=min(low, value), max_value=max(high, value),
        value=value, step=step, format="%d TL", key=key)


def risk_chart(simulation):
    curve, current = simulation["curve"], simulation["current"]
    top = max(0.30, max(p["score"] for p in curve) * 1.1)
    right = curve[-1]["credit_amount"] * 1.03

    figure = go.Figure()
    for status, low, high, color in ZONES:
        if low >= top:
            continue
        figure.add_hrect(
            y0=low, y1=min(high, top), fillcolor=color, opacity=0.12, line_width=0)
        figure.add_annotation(
            x=1.01, xref="paper", xanchor="left", y=(low + min(high, top)) / 2,
            text=f"<b>{DECISION_LABELS[status]}</b>", showarrow=False,
            font=dict(color=MUTED, size=13))

    figure.add_scatter(
        x=[p["credit_amount"] for p in curve], y=[p["score"] for p in curve],
        mode="lines", line=dict(color=INK, width=2),
        customdata=[[money(p["credit_amount"]), money(p["monthly_payment"]),
                     percent(p["score"]), DECISION_LABELS[p["decision"]]] for p in curve],
        hovertemplate="<b>%{customdata[0]}</b> loan, %{customdata[1]} installment<br>"
                      "Risk score %{customdata[2]} · %{customdata[3]}<extra></extra>")

    best = simulation["highest_approved"]
    if best:
        label = "Legal term limit" if simulation["limited_by_term"] else "Highest positive"
        near_right = best["credit_amount"] > right * 0.7
        figure.add_vline(x=best["credit_amount"], line=dict(color=MUTED, width=1.5, dash="6px,4px"))
        figure.add_annotation(
            x=best["credit_amount"], y=top, yanchor="top",
            xanchor="right" if near_right else "left", xshift=-6 if near_right else 6,
            text=f"{label}: {money(best['credit_amount'])}", showarrow=False,
            font=dict(color=INK, size=13))

    figure.add_scatter(
        x=[current["credit_amount"]], y=[current["score"]], mode="markers",
        marker=dict(color=INK, size=14, line=dict(color="white", width=2)),
        hoverinfo="skip")

    ticks = [t for t in (0, 0.10, 0.25, 0.50, 0.75, 1.0) if t <= top]
    figure.update_layout(
        height=400, margin=dict(l=60, r=80, t=10, b=55), showlegend=False,
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(color=MUTED), hovermode="closest", hoverdistance=60)
    figure.update_xaxes(
        title="Loan amount (TL)", range=[0, right], tickformat=",.0f",
        showgrid=False, linecolor="#c2c2c2", fixedrange=True)
    figure.update_yaxes(
        title="Risk score", range=[0, top], tickvals=ticks,
        ticktext=[percent(t, 0) for t in ticks], gridcolor=GRID, fixedrange=True)
    st.plotly_chart(
        figure, use_container_width=True, theme=None, config={"displayModeBar": False})


@st.fragment
def simulator(profile, key):
    cards = st.container()
    controls, chart = st.columns([1, 2.4], gap="large")

    with controls:
        credit = slider("Loan amount", int(profile["credit_amount"]),
                        20000, 1000000, 5000, f"credit_{key}")
        payment = slider("Monthly installment", int(profile["monthly_payment"]),
                         1000, 60000, 500, f"payment_{key}")
        income = slider("Monthly net income", int(profile["monthly_income"]),
                        15000, 200000, 1000, f"income_{key}")
        if payment > credit:
            st.warning("The monthly installment cannot be higher than the loan amount.")
            return
        term_note = st.container()

    simulation = session.call(api_client.simulate, {
        **profile, "credit_amount": credit, "monthly_payment": payment,
        "monthly_income": income})
    current, best = simulation["current"], simulation["highest_approved"]

    term = simulation["term"]
    months = term["months"]
    if warning := term_text(term):
        term_note.warning(f"**Over the legal loan term.** {warning}")
    else:
        term_note.caption(f"Repayment takes {months} months before interest.")

    if best:
        note = f"{money(best['monthly_payment'])} a month for {months} months"
    elif simulation["limited_by_term"]:
        note = "This repayment time is over the legal limit"
    else:
        note = "With this income and repayment time"

    with cards:
        c1, c2, c3 = st.columns(3)
        with c1:
            badge(current["decision"])
        with c2:
            card("Risk score", percent(current["score"]), "📊",
                 "Model and credit rules combined")
        with c3:
            card("Highest amount for Positive",
                 money(best["credit_amount"]) if best else "None", "🎯",
                 note)
        st.write("")

    with chart:
        risk_chart(simulation)
        st.caption(
            "Along the line, the installment changes in proportion to the amount. "
            "If it exceeds half of the income, the result is Negative.")


st.title("📈 Credit Simulator")
st.caption("Move the sliders to see how the risk and the result change.")

def own_profiles():
    """Kişinin kendi bilgileri: bu oturumdaki son değerlendirme ve kayıtlı sonuçlar."""
    state, profiles = st.session_state, {}
    last = state["last_payload"] if state.get("result") else None
    if last:
        profiles[f"last_{state.get('form_version', 0)}"] = (
            f"My latest assessment · {describe(last)}", last)

    if session.user():
        for item in session.call(api_client.my_applications):
            data = item["application_data"]
            # Eski biçimde kaydedilmiş başvurular simülatörde açılamaz
            if "monthly_income" in data and data != last:
                profiles[f"saved_{item['application_id']}"] = (
                    f"Saved result, {date(item['created_at'])} · {describe(data)}", data)
    return profiles


def describe(data):
    return f"{money(data['credit_amount'])} loan, {money(data['monthly_payment'])} installment"


def invite():
    """Kişinin kendi sonucu yokken forma yönlendirir."""
    text, button = st.columns([3, 1], vertical_alignment="center")
    text.markdown(
        "This is an **example person**. Enter your own details to use your data.")
    if button.button("Use my own details", type="primary", use_container_width=True):
        st.session_state["back_to_simulator"] = True
        st.session_state["active_tab"] = "input"
        st.switch_page("views/degerlendirme.py")
    if not session.user():
        st.page_link("views/giris.py", label="Have a saved result? Sign in", icon="🔑")


profiles = own_profiles()
if not profiles:
    invite()
profiles["example"] = ("Example person", EXAMPLE)

key = "example"
if len(profiles) > 1:
    key = st.selectbox(
        "Whose details?", list(profiles), format_func=lambda k: profiles[k][0])
if key == "example":
    st.markdown(f"**Example person:** {EXAMPLE_TEXT}")

simulator(profiles[key][1], key)
