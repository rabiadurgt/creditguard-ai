"""
Müşteri modelinin özellikleri.

Eğitim ve tahmin aynı `_assemble` fonksiyonunu kullanır; böylece formdan gelen
bilgiler modele eğitimdekiyle aynı biçimde ulaşır.

Tutarlar modele yalnızca oran olarak girer. Veri setinin para birimi
belirtilmediği için ham tutarlar kullanılmaz.

Kredi / taksit oranı bilerek kullanılmaz: veri setinde bu oran, kredi veren
kurumun ürün tarifelerini ele veriyor. Model onu ezberleyince taksitteki küçük
bir değişiklik sonucu rastgele değiştiriyordu.
"""

import numpy as np
import pandas as pd

EMPLOYMENT_STATUS = {"employed": 0, "civil_servant": 1, "retired": 2, "not_working": 3}
EDUCATION = {"lower_secondary": 0, "secondary": 1, "incomplete_higher": 2, "higher": 3}
MARITAL_STATUS = {"married": 0, "single": 1, "separated": 2, "widowed": 3}
HOUSING = {"own_or_family_house": 0, "with_parents": 1, "rented": 2, "other": 3}

# Veri setindeki değerlerin formdaki seçeneklere karşılığı
_EMPLOYMENT_RAW = {
    "Working": "employed",
    "Commercial associate": "employed",
    "Businessman": "employed",
    "Maternity leave": "employed",
    "State servant": "civil_servant",
    "Pensioner": "retired",
    "Unemployed": "not_working",
    "Student": "not_working",
}
_EDUCATION_RAW = {
    "Lower secondary": "lower_secondary",
    "Secondary / secondary special": "secondary",
    "Incomplete higher": "incomplete_higher",
    "Higher education": "higher",
    "Academic degree": "higher",
}
_MARITAL_RAW = {
    "Married": "married",
    "Civil marriage": "married",
    "Single / not married": "single",
    "Separated": "separated",
    "Widow": "widowed",
}
_HOUSING_RAW = {
    "House / apartment": "own_or_family_house",
    "With parents": "with_parents",
    "Rented apartment": "rented",
    "Municipal apartment": "other",
    "Office apartment": "other",
    "Co-op apartment": "other",
}

# Özellik -> monotonluk (+1: arttıkça risk azalmaz, -1: arttıkça risk artmaz)
FEATURES = {
    "credit_income_ratio": 1,
    "payment_income_ratio": 1,
    "age_years": 0,
    "employment_years": -1,
    "employment_status": 0,
    "education": 0,
    "marital_status": 0,
    "housing": 0,
    "household_size": 0,
    "children": 0,
    "owns_car": 0,
    "owns_home": 0,
    "active_loans": 1,
    "late_ratio_12m": 1,
}


def _assemble(**c) -> pd.DataFrame:
    df = pd.DataFrame({
        "credit_income_ratio": c["credit"] / c["income"],
        "payment_income_ratio": c["payment"] / c["income"],
        **{k: c[k] for k in FEATURES if k in c},
    })
    df = df.replace([np.inf, -np.inf], np.nan).astype(float)
    return df[list(FEATURES)]


def from_feature_store(df: pd.DataFrame) -> pd.DataFrame:
    """Eğitim: feature store tablosundan özellikleri üretir."""
    return _assemble(
        credit=df["AMT_CREDIT"],
        income=df["AMT_INCOME_TOTAL"],
        payment=df["AMT_ANNUITY"],
        age_years=-df["DAYS_BIRTH"] / 365,
        employment_years=-df["DAYS_EMPLOYED"] / 365,
        employment_status=df["NAME_INCOME_TYPE"].map(_EMPLOYMENT_RAW).map(EMPLOYMENT_STATUS),
        education=df["NAME_EDUCATION_TYPE"].map(_EDUCATION_RAW).map(EDUCATION),
        marital_status=df["NAME_FAMILY_STATUS"].map(_MARITAL_RAW).map(MARITAL_STATUS),
        housing=df["NAME_HOUSING_TYPE"].map(_HOUSING_RAW).map(HOUSING),
        household_size=df["CNT_FAM_MEMBERS"],
        children=df["CNT_CHILDREN"],
        owns_car=(df["FLAG_OWN_CAR"] == "Y"),
        owns_home=(df["FLAG_OWN_REALTY"] == "Y"),
        active_loans=df["bureau_active_loans"],
        late_ratio_12m=df["recent_12m_late_ratio"],
    )


def late_ratio(paid: int, late: int) -> float:
    """Son 12 ayda taksit yoksa oran bilinmiyor (NaN) sayılır."""
    return late / paid if paid else np.nan


def from_application(a: dict) -> pd.DataFrame:
    """Tahmin: formdan gelen başvurudan özellikleri üretir."""
    working = a["employment_status"] in ("employed", "civil_servant")
    return _assemble(
        credit=pd.Series([a["credit_amount"]], dtype=float),
        income=pd.Series([a["monthly_income"]], dtype=float),
        payment=pd.Series([a["monthly_payment"]], dtype=float),
        age_years=a["age"],
        employment_years=a["employment_years"] if working else np.nan,
        employment_status=EMPLOYMENT_STATUS[a["employment_status"]],
        education=EDUCATION[a["education"]],
        marital_status=MARITAL_STATUS[a["marital_status"]],
        housing=HOUSING[a["housing"]],
        household_size=a["household_size"],
        children=a["children"],
        owns_car=a["owns_car"],
        owns_home=a["owns_home"],
        active_loans=a["active_loans"],
        late_ratio_12m=late_ratio(a["installments_12m"], a["late_installments_12m"]),
    )
