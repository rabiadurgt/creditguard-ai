import streamlit as st

EDUCATION = {
    "lower_secondary": "Middle school or below",
    "secondary": "High school",
    "incomplete_higher": "University (ongoing or not completed)",
    "higher": "University degree or higher",
}
MARITAL_STATUS = {
    "married": "Married",
    "single": "Single",
    "separated": "Divorced or separated",
    "widowed": "Widowed",
}
EMPLOYMENT_STATUS = {
    "employed": "Employed (private sector or own business)",
    "civil_servant": "Public sector employee",
    "retired": "Retired",
    "not_working": "Not working, or a student",
}
HOUSING = {
    "own_or_family_house": "In my own or a family-owned home",
    "with_parents": "With my parents",
    "rented": "Rented home",
    "other": "Other (staff or social housing, etc.)",
}


def clear_form():
    """Formu boşaltır: anahtarlar değişince alanlar baştan oluşur."""
    st.session_state["form_version"] = st.session_state.get("form_version", 0) + 1
    for name in ("result", "last_payload", "previous", "saved"):
        st.session_state.pop(name, None)


def render_applicant_form():
    """Formu çizer. (gönderildi mi, başvuru, eksik alanlar) döndürür."""

    # Sonuç ekranından dönünce önceki cevaplar formda kalır
    saved = st.session_state.get("last_payload") or {}
    version = st.session_state.get("form_version", 0)
    missing = []

    def key(name):
        return f"{name}_{version}"

    def number(label, name, help=None, **kwargs):
        value = st.number_input(
            label, value=saved.get(name), key=key(name), help=help, **kwargs
        )
        if value is None:
            missing.append(label)
        return value

    def choice(label, name, options, help=None):
        keys = list(options)
        value = st.selectbox(
            label, keys,
            index=keys.index(saved[name]) if name in saved else None,
            format_func=options.get, placeholder="Select",
            key=key(name), help=help,
        )
        if value is None:
            missing.append(label)
        return value

    def yes_no(label, name):
        return choice(label, name, {True: "Yes", False: "No"})

    st.markdown("## 👤 Your Details")
    st.caption("Enter all amounts in Turkish lira (TL).")

    with st.expander("💰 Income and loan", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            income = number(
                "Monthly net income (TL)", "monthly_income",
                "The total amount you take home each month.", min_value=1, step=1000)
            credit = number(
                "Loan amount you want (TL)", "credit_amount",
                min_value=1, step=1000)
        with c2:
            payment = number(
                "Monthly installment you plan to pay (TL)", "monthly_payment",
                "The monthly installment shown by your bank's loan calculator. "
                "If you don't know it, enter what you can pay each month.",
                min_value=1, step=500)
            if income and payment:
                st.caption(
                    f"The installment is {payment / income * 100:.0f}% of your monthly income.")

    with st.expander("👤 Personal details", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            age = number("Age", "age", min_value=18, max_value=100)
            education = choice("Education", "education", EDUCATION)
            marital = choice("Marital status", "marital_status", MARITAL_STATUS)
        with c2:
            household = number(
                "How many people live in your home?", "household_size",
                "Include yourself.", min_value=1, max_value=20)
            children = number(
                "How many of your children live with you?", "children",
                min_value=0, max_value=19)

    with st.expander("💼 Work and home", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            employment = choice(
                "Employment status", "employment_status", EMPLOYMENT_STATUS)
            years = 0
            if employment in ("employed", "civil_servant"):
                years = number(
                    "Years in your current job", "employment_years",
                    "Enter 0 if less than one year.", min_value=0, max_value=60)
            housing = choice("Where do you live?", "housing", HOUSING)
        with c2:
            owns_home = yes_no("Do you own a home?", "owns_home")
            owns_car = yes_no("Do you own a car?", "owns_car")

    with st.expander("📚 Existing loans", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            loans = number(
                "How many loans are you paying now?", "active_loans",
                "Include credit cards. Enter 0 if none.",
                min_value=0, max_value=50)
        with c2:
            paid = number(
                "Installments paid in the last 12 months", "installments_12m",
                "Total across all your loans. Enter 0 if none.",
                min_value=0, max_value=500)
            late = 0
            if paid:
                late = number(
                    "How many of them were paid late?", "late_installments_12m",
                    min_value=0, max_value=500)

    payload = {
        "monthly_income": income,
        "credit_amount": credit,
        "monthly_payment": payment,
        "age": age,
        "education": education,
        "marital_status": marital,
        "household_size": household,
        "children": children,
        "employment_status": employment,
        "employment_years": years,
        "housing": housing,
        "owns_home": owns_home,
        "owns_car": owns_car,
        "active_loans": loans,
        "installments_12m": paid,
        "late_installments_12m": late,
    }

    _, center, _ = st.columns([2, 3, 2])
    with center:
        b1, b2 = st.columns(2)
        with b1:
            st.button("↺ Clear form", on_click=clear_form, use_container_width=True)
        with b2:
            submitted = st.button(
                "🔍 Assess", type="primary", use_container_width=True)

    return submitted, payload, missing


def find_errors(p):
    """Birbiriyle uyuşmayan cevapları bulur. API de aynı kontrolleri yapar."""
    errors = []
    if p["monthly_payment"] > p["credit_amount"]:
        errors.append("The monthly installment cannot be higher than the loan amount.")
    if p["children"] >= p["household_size"]:
        errors.append("The number of people in your home, including you, must be higher than the number of children.")
    if p["late_installments_12m"] > p["installments_12m"]:
        errors.append("Late installments cannot be more than installments paid.")
    if p["employment_years"] > p["age"] - 14:
        errors.append("Your years in the job do not match your age.")
    return errors
