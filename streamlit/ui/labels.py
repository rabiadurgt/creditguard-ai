"""Ekranda kullanılan adlar ve sayı biçimleri."""

from datetime import datetime

DECISION_LABELS = {"APPROVE": "Positive", "REVIEW": "Borderline", "REJECT": "Negative"}
DECISION_ICONS = {"APPROVE": "✅", "REVIEW": "⚠️", "REJECT": "❌"}

FEATURE_LABELS = {
    "credit_income_ratio": "Loan amount vs. income",
    "payment_income_ratio": "Installment vs. income",
    "age_years": "Age",
    "employment_years": "Time in current job",
    "employment_status": "Employment status",
    "education": "Education",
    "marital_status": "Marital status",
    "housing": "Housing",
    "household_size": "Household size",
    "children": "Children",
    "owns_car": "Car ownership",
    "owns_home": "Home ownership",
    "active_loans": "Open loans",
    "late_ratio_12m": "Recent late payments",
    # Yalnızca eski modelle kaydedilmiş sonuçlarda bulunur
    "credit_payment_ratio": "Repayment time (loan / installment)",
}

# Kayıtlardaki kural ve politika adlarının ekrandaki karşılığı. Metinler kayıttan
# değil buradan gelir; eski, Türkçe kayıtlar da böylece İngilizce açılır.
RULE_LABELS = {
    "Low Income": "Income below the policy limit",
    "High Credit Exposure": "Loan above twice the yearly income",
    "High Payment Burden": "Installment above 30% of income",
    "Payment Over Limit": "Installment above half of income",
    "Insufficient Employment": "Less than one year in the job",
    "No Employment": "Not currently working",
    "Young Applicant": "Short credit history likely due to age",
    "Late Payment History": "Over 40% of installments paid late",
    "Multiple Active Credits": "Five or more open loans",
    "Large Household": "Large household",
}
PASSED_POLICY_LABELS = {
    "Credit Policy": "Loan amount fits income",
    "Income Policy": "Sufficient income",
    "Employment Policy": "Stable employment",
    "Family Policy": "Household size OK",
    "Collateral Policy": "Home owner",
    # İngilizceye geçmeden önceki kayıtlar
    "Kredi Politikası": "Loan amount fits income",
    "Gelir Politikası": "Sufficient income",
    "Çalışma Politikası": "Stable employment",
    "Aile Politikası": "Household size OK",
    "Teminat Politikası": "Home owner",
}


def decision(status):
    return f"{DECISION_ICONS[status]} {DECISION_LABELS[status]}"


def number(value, digits=0):
    """1234.5 -> 1,234.5"""
    return f"{value:,.{digits}f}"


def money(value):
    return number(value) + " TL"


def percent(share, digits=1):
    return number(share * 100, digits) + "%"


def date(value):
    return datetime.fromisoformat(value).astimezone().strftime("%d %b %Y, %H:%M")


def parse_impacts(explanations):
    """["age_years: impact -0.12", ...] -> [("Age", -0.12), ...]"""
    pairs = (text.split(": impact") for text in explanations)
    return [(FEATURE_LABELS.get(name, name), float(impact)) for name, impact in pairs]
