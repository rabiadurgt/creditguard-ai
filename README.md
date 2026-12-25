# 🛡️ CreditGuard AI

### Explainable credit pre-assessment: machine learning, rules and policy retrieval

CreditGuard AI estimates the risk of payment difficulty for a loan application, explains the result, and recalculates what would improve it. Anyone can try it without an account.

It is a portfolio project. It is not connected to a bank and does not make real credit decisions. Amounts are in Turkish lira (TL).

![Credit simulator](assets/screenshots/simulator.png)

---

## ✨ What It Does

1. **Form:** 16 questions an applicant can answer without technical knowledge.
2. **Result:** `Positive`, `Borderline` or `Negative`, with a risk score.
3. **Reasons:** the rules and policies that applied, and the inputs that moved the model most (TreeSHAP).
4. **Suggestions:** the smallest change in amount, installment, open loans or late payments that improves the result. Each one comes from re-running the assessment. Suggestions that would exceed the legal loan term are left out. Age, marital status and similar inputs are never suggested.
5. **Retry:** change the amount or installment and compare with the previous result.
6. **Simulator:** move the amount, installment and income sliders and see the risk curve and the highest amount that still gets a positive result. It opens with your latest or saved result, or with an example applicant if you have none.

Results are stored only when a signed-in user saves them.

![Assessment result](assets/screenshots/result.png)

---

## 🏗️ Architecture

```mermaid
flowchart LR
    F[Application form<br/>Streamlit] --> API[FastAPI]
    API --> M[LightGBM<br/>14 features]
    API --> R[Rules]
    API --> P[Policy retrieval<br/>MiniLM + FAISS]
    M --> D[Decision score]
    R --> D
    P --> D
    M --> S[TreeSHAP reasons]
    D --> O[Result and suggestions]
    S --> O
    O -. on request .-> DB[(SQLite)]
```

---

## 🎯 Decision

The decision score is the higher of the model's probability and the fused score
(model 55%, rules 30%, policies 15%). Rules and policies can only make the result
stricter; they never lower the risk the model sees.

| Decision score   | API value | Shown as   |
| ---------------: | --------- | ---------- |
|         `< 0.10` | `APPROVE` | Positive   |
|  `0.10 – < 0.25` | `REVIEW`  | Borderline |
|         `≥ 0.25` | `REJECT`  | Negative   |

### Rules

Each rule that applies adds points; 100 points equal a risk of 1.0 (`src/agent/business_rules.py`).

| Rule | Points |
| --- | ---: |
| Net monthly income below 36,500 TL | 20 |
| Credit amount above twice the yearly income | 25 |
| Installment above 30% of monthly income | 15 |
| Installment above half of monthly income | always `REJECT` |
| Less than one year in the current job | 20 |
| Not working | 20 |
| Younger than 25 | 10 |
| More than 40% of installments late in the last 12 months | 25 |
| Five or more open loans | 15 |
| Household of six or more | 5 |

The thresholds, weights and rule points were chosen for this project. They are not banking standards.

---

### Legal loan term

Consumer loans can run for at most 36 months up to 250,000 TL and 24 months above it (BDDK decision no. 11620, 17 December 2026). The form does not ask for a term, so the app divides the amount by the installment. This leaves out interest, so the real term is longer. When even this figure is over the limit, the app shows a warning; the result itself does not change. The limits are in `src/config/limits.py`.

---

## 📊 Model

**Data:** [Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk), 307,511 past loans, 8.1% with payment difficulty.

**Model:** LightGBM on 14 features that an applicant can know (`src/customer/features.py`): credit / income, installment / income, age, years in job, employment status, education, marital status, housing, household size, children, car and home ownership, open loans, and the share of late installments in the last 12 months. Amounts enter only as ratios, because the dataset does not state its currency.

| Metric (5-fold cross-validation) |     Result |
| -------------------------------- | ---------: |
| Mean ROC-AUC                     | **0.6701** |
| Standard deviation               | **0.0010** |

Out-of-fold groups, by the model's probability alone:

| Group      | Share of loans | Actual payment difficulty |
| ---------- | -------------: | ------------------------: |
| Positive   |          73.4% |                      5.8% |
| Borderline |          25.4% |                     13.9% |
| Negative   |           1.3% |                     25.3% |

### Accuracy given up on purpose

* **External credit scores were removed.** The earlier model with all features reached 0.789 ROC-AUC on a holdout set, but it needed scores that applicants cannot know.
* **The credit / installment ratio was removed.** With it, ROC-AUC was 0.710, but the model had memorized the original lender's product tariffs. When the installment was varied by ±20%, the result flipped back and forth for 45% of a 1,500-person sample. Without it, for none.
* **Monotonic constraints were added.** With everything else equal, a higher installment or credit amount never lowers the estimated risk.

Retrain from the project root (requires `data/processed/train_feature_store.parquet`):

```bash
python -m src.customer.train
```

---

## 📚 Policy Retrieval (RAG)

Five short policy documents in `data/policies/` are embedded with `all-MiniLM-L6-v2`, searched with FAISS and ordered by a keyword score. Each retrieved policy is then applied with thresholds in code. With only five documents, all of them are retrieved every time; the structure is there so that more can be added. No large language model is used.

The minimum income is `MIN_MONTHLY_INCOME_TL` in `src/config/limits.py`. Keep it in sync with `data/policies/policy_income.md`.

---

## ⚠️ Limits

* The data is not from Turkey, and performance on Turkish applicants has not been measured.
* The information entered is not verified.
* The model uses inputs such as age and marital status. Fairness between groups has not been measured yet.
* Suggestions show how the estimate changes. They do not guarantee the same effect in real life.

---

## 🧰 Technology

`Python · LightGBM · scikit-learn · pandas · FAISS · sentence-transformers · FastAPI · Pydantic · SQLAlchemy · SQLite · Streamlit · pytest`

---

## 📁 Project Structure

```text
creditguard-ai/
├── artifacts/        model and training record
├── data/policies/    policy documents
├── notebooks/        exploration and earlier models
├── src/
│   ├── agent/        rules, policies, decision
│   ├── api/          FastAPI application and accounts
│   ├── config/       limits, database, tables
│   ├── customer/     form schema, features, training, suggestions, simulator
│   ├── explainability/
│   └── rag/          policy retrieval
├── streamlit/
│   ├── Home.py       menu
│   ├── ui/           shared screen parts
│   └── views/        pages
└── tests/
```

---

## 🚀 Installation

Requires Python 3.10, 3.11 or 3.12. Some pinned packages have no version for 3.13. The first start downloads a small language model, so it needs an internet connection.

```bash
git clone https://github.com/rabiadurgt/creditguard-ai.git
cd creditguard-ai
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

No database setup is needed: the API creates a local SQLite file, `data/creditguard.db`, on first start. To use PostgreSQL instead, add these lines to `.env`:

```text
DB_BACKEND=postgresql
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/DATABASE
```

## ▶️ Run

Start the API from the project root:

```bash
uvicorn src.api.app:app --port 8000
```

Start the interface in a second terminal:

```bash
cd streamlit
streamlit run Home.py
```

The interface opens at `http://localhost:8501`. API documentation is at `http://127.0.0.1:8000/docs`.

## 🧪 Tests

```bash
python -m pytest tests
```

---

## 🔌 API

| Endpoint | Who | Purpose |
| --- | --- | --- |
| `POST /predict` | Everyone | Evaluate; nothing is stored |
| `POST /simulate` | Everyone | Risk by loan amount, and the highest amount with a positive result |
| `POST /applications` | Signed in | Evaluate and save |
| `GET /applications` | Signed in | Own saved results |
| `POST /auth/register`, `/auth/login`, `/auth/logout` | Everyone | Account and session (8 hours) |

---

## 🎥 Demo of the Earlier Version

[Watch the video](https://drive.google.com/file/d/14rKJe5IFnvH3ZNjXbBY94yIqKMQy8tEn/view?usp=sharing). It shows the first version of the interface; the screens above are current.

---

## 🔮 Next Steps

* Fairness and bias analysis
* Validation on Turkish data
* Docker and CI

---

## 👩‍💻 Author

**Rabia Durgut**

Computer Engineering Graduate | AI & ML Engineer

[GitHub](https://github.com/rabiadurgt) · [LinkedIn](https://www.linkedin.com/in/rabiadurgut/)

---

## ⭐ CreditGuard AI

**From default prediction to explainable, policy-aware credit decisions.**