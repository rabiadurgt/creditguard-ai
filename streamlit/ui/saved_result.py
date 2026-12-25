"""Bir sonucun tek bakışta okunan özeti. Yeni ve kayıtlı sonuçlarda aynıdır."""

from html import escape

import streamlit as st

from ui.applicant_form import EDUCATION, EMPLOYMENT_STATUS, HOUSING, MARITAL_STATUS
from ui.labels import (
    DECISION_ICONS,
    DECISION_LABELS,
    PASSED_POLICY_LABELS,
    RULE_LABELS,
    money,
    number,
    parse_impacts,
    percent,
)
from ui.result_view import MEANING

# Karar sınırları: src/config/limits.py
ZONES = [("APPROVE", 0.0, 0.10), ("REVIEW", 0.10, 0.25), ("REJECT", 0.25, 1.0)]
GAUGE_END = 0.40


def _header(result, data):
    status = result["decision"]["status"]
    risk, score = result["risk_score"], result["audit"]["decision_score"]

    text = MEANING[status]
    if score > risk:
        text += (f" The model estimated {percent(risk)}; the credit rules made "
                 "the result stricter.")

    # Eski kayıtlarda vade bilgisi yok
    term, term_line = result.get("term"), ""
    if term and term["over_limit"]:
        term_line = (f"<p>⚠️ Repayment takes {term['months']} months before interest; "
                     f"the legal limit is {term['max_months']} months.</p>")

    facts = [
        ("Loan", money(data["credit_amount"])),
        ("Monthly installment", money(data["monthly_payment"])),
        ("Share of income",
         percent(data["monthly_payment"] / data["monthly_income"], 0)),
    ]
    return (
        '<div class="sr-head"><div>'
        f'<span class="sr-status sr-{status}">{DECISION_ICONS[status]} '
        f'{DECISION_LABELS[status]}</span><p>{escape(text)}</p>{term_line}</div>'
        '<div class="sr-facts">'
        + "".join(f"<div><span>{label}</span><b>{value}</b></div>" for label, value in facts)
        + "</div></div>"
    )


def _gauge(result):
    score = result["audit"]["decision_score"]
    end = max(GAUGE_END, min(score * 1.1, 1.0))
    position = score / end * 100

    zones = "".join(
        f'<div class="sr-zone sr-zone-{status}" style="width:{(min(high, end) - low) / end * 100:.2f}%">'
        f"<span>{DECISION_LABELS[status]}</span></div>"
        for status, low, high in ZONES
    )
    ticks = "".join(
        f'<span style="left:{low / end * 100:.2f}%">{percent(low, 0)}</span>'
        for _, low, _ in ZONES
    )
    return (
        '<div class="sr-gauge">'
        # Etiket kaydıkça kendi genişliği kadar geri çekilir, kenardan taşmaz
        f'<div class="sr-score" style="left:{position:.2f}%;'
        f'transform:translateX(-{position:.2f}%)">Risk score <b>{percent(score)}</b></div>'
        f'<div class="sr-bar">{zones}<i style="left:{position:.2f}%"></i></div>'
        f'<div class="sr-ticks">{ticks}</div></div>'
    )


def _impacts(result):
    impacts = parse_impacts(result["explanations"])
    largest = max((abs(impact) for _, impact in impacts), default=0) or 1

    rows = ""
    for name, impact in impacts:
        side = "up" if impact >= 0 else "down"
        bar = (f'<i class="sr-{side}" style="width:{abs(impact) / largest * 100:.1f}%"></i>')
        effect = "raised" if impact >= 0 else "lowered"
        rows += (
            f'<div class="sr-row" title="{escape(name)}: {effect} the risk">'
            f"<span>{escape(name)}</span>"
            f'<div class="sr-left">{bar if side == "down" else ""}</div>'
            f'<div class="sr-right">{bar if side == "up" else ""}</div></div>'
        )
    return (
        '<div class="sr-box"><h5>What affected the risk?</h5>'
        '<div class="sr-row sr-axis"><span></span><div class="sr-left">← lowered</div>'
        f'<div class="sr-right">raised →</div></div>{rows}</div>'
    )


def _rules(result):
    warnings = [RULE_LABELS.get(rule["name"], rule["message"])
                for rule in result["triggered_rules"]]
    passed = [PASSED_POLICY_LABELS.get(m["policy"], m["message"])
              for m in result["matched_policies"] if m["status"] == "PASS"]
    chips = "".join(f'<span class="sr-chip sr-warn">! {escape(w)}</span>' for w in warnings)
    chips += "".join(f'<span class="sr-chip sr-ok">✓ {escape(p)}</span>' for p in passed)
    return f'<div class="sr-box"><h5>Credit rules</h5><div class="sr-chips">{chips}</div></div>'


def _answers(data):
    def yes_no(value):
        return "Yes" if value else "No"

    job = [("Employment", EMPLOYMENT_STATUS[data["employment_status"]])]
    if data["employment_status"] in ("employed", "civil_servant"):
        job.append(("Time in job", f"{number(data['employment_years'])} years"))

    groups = {
        "Income and loan": [
            ("Monthly net income", money(data["monthly_income"])),
            ("Loan amount", money(data["credit_amount"])),
            ("Monthly installment", money(data["monthly_payment"])),
        ],
        "Personal": [
            ("Age", data["age"]),
            ("Education", EDUCATION[data["education"]]),
            ("Marital status", MARITAL_STATUS[data["marital_status"]]),
            ("People in household", data["household_size"]),
            ("Children", data["children"]),
        ],
        "Work and home": [
            *job,
            ("Lives in", HOUSING[data["housing"]]),
            ("Owns a home", yes_no(data["owns_home"])),
            ("Owns a car", yes_no(data["owns_car"])),
        ],
        "Existing loans": [
            ("Open loans", data["active_loans"]),
            ("Installments paid, last 12 months", data["installments_12m"]),
            ("Paid late", data["late_installments_12m"]),
        ],
    }
    cells = "".join(
        f"<div><h6>{title}</h6>"
        + "".join(f"<p><span>{label}</span><b>{escape(str(value))}</b></p>"
                  for label, value in rows)
        + "</div>"
        for title, rows in groups.items()
    )
    return (
        '<details class="sr-answers"><summary>Your details</summary>'
        f'<div class="sr-grid">{cells}</div></details>'
    )


def show_result(result, data, with_answers=False):
    st.markdown(
        f'<div class="sr">{_header(result, data)}{_gauge(result)}'
        f'<div class="sr-columns">{_impacts(result)}{_rules(result)}</div>'
        f"{_answers(data) if with_answers else ''}</div>",
        unsafe_allow_html=True,
    )
