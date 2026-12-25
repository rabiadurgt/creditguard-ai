"""Bir değerlendirmenin sonucunu gösteren parçalar."""

import streamlit as st

from ui.labels import decision, money

MEANING = {
    "APPROVE": "The risk of payment difficulty looks low.",
    "REVIEW": "The risk is neither low nor high; the result is in between.",
    "REJECT": "The risk of payment difficulty looks high.",
}
BADGES = {
    "APPROVE": "status-badge-approved",
    "REVIEW": "status-badge-review",
    "REJECT": "status-badge-rejected",
}


def card(title, value, icon, subtitle):
    st.markdown(
        f'<div class="card"><div class="card-top"><span class="card-icon">{icon}</span>'
        f'<span class="kpi-title">{title}</span></div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-subtitle">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


def badge(status):
    st.markdown(
        f'<div class="{BADGES[status]}"><div class="kpi-title">Result</div>'
        f'<div class="kpi-value">{decision(status)}</div></div>',
        unsafe_allow_html=True,
    )


def term_text(term):
    """Yasal vade sınırı aşılıyorsa uyarı metni, aşılmıyorsa boş."""
    if not term or not term["over_limit"]:
        return ""
    return (
        f"With this installment, repayment takes {term['months']} months before "
        f"interest, and longer with it. The legal limit for this amount is "
        f"{term['max_months']} months, so the installment must be above "
        f"{money(term['min_payment'])}."
    )


def suggestion_condition(suggestion, data):
    """Önerinin ne olduğunu yazar."""
    changes = suggestion["changes"]
    credit = money(changes.get("credit_amount", 0))
    payment = money(changes.get("monthly_payment", 0))
    return {
        "credit": f"Loan amount of {credit}",
        "payment": f"Installment of {payment} (longer repayment)",
        "both": f"Loan amount of {credit} with an installment of {payment}",
        "loans": f"Open loans down from {data['active_loans']} to "
                 f"{changes.get('active_loans')}",
        "late": "No late installments in the last 12 months",
    }[suggestion["kind"]]
