import streamlit as st

import api_client
from ui import session
from ui.labels import date, decision, money
from ui.saved_result import show_result

session.require()

st.title("📂 My Saved Results")

# Eski biçimde kaydedilmiş başvurular bu ekranda gösterilemez
saved = [
    a for a in session.call(api_client.my_applications)
    if "monthly_income" in a["application_data"]
]

if not saved:
    st.info("You have no saved results yet. You can save one after an assessment.")

for number, item in enumerate(saved):
    data, result = item["application_data"], item["assessment_result"]
    title = (
        f"{decision(result['decision']['status'])} · {money(data['credit_amount'])} loan · "
        f"{money(data['monthly_payment'])} installment · {date(item['created_at'])}"
    )
    with st.expander(title, expanded=number == 0):
        show_result(result, data, with_answers=True)
