# 🛡️ CreditGuard AI

### Explainable credit pre-assessment: machine learning, rules and policy retrieval

CreditGuard AI estimates the risk of payment difficulty for a loan application, explains the result, and recalculates what would improve it.

It is a portfolio project. It is not connected to a bank and does not make real credit decisions.

<!-- DEMO VIDEO: drag the mp4 onto the empty line below -->

https://github.com/user-attachments/assets/cf5209a9-77a7-46b1-800d-17826ce82a6c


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

![CreditGuard AI architecture](assets/architecture.png)

<details>
<summary><b>What happens in one request</b></summary>

1. **Validation:** Pydantic checks types, ranges and consistency, such as late installments not exceeding paid ones (`src/customer/schema.py`).
2. **Features:** the answers become 14 model inputs, built by the same function that training uses (`src/customer/features.py`).
3. **Prediction:** LightGBM returns the probability of payment difficulty.
4. **Policy retrieval:** the matching policy texts are found with embeddings and FAISS (`src/rag/`).
5. **Explanation:** TreeSHAP returns the five inputs that moved the model most (`src/explainability/`).
6. **Decision:** rules, policy checks and the model's probability are combined into one score (`src/decision/`).
7. **Suggestions:** steps 2, 3 and 6 run again with smaller amounts, fewer loans or no late payments (`src/customer/suggestions.py`).

</details>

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

Each rule that applies adds points; 100 points equal a risk of 1.0 (`src/decision/business_rules.py`).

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

<details>
<summary><b>How the score is calculated, with an example</b></summary>

```text
fused score    = 0.55 × model + 0.30 × rules + 0.15 × policies
decision score = max(model, fused score)
               = at least 0.25 if the installment is above half of income
```

Example: 45,000 TL income, 300,000 TL loan, 15,000 TL installment, six months in the job.

| Part | Value | Why |
| --- | ---: | --- |
| Model | 0.058 | LightGBM probability |
| Rules | 0.35 | Installment above 30% of income (15) and less than one year in the job (20) |
| Policies | 0.25 | Employment policy (0.20) and no home as collateral (0.05) |
| Fused score | 0.174 | 0.55 × 0.058 + 0.30 × 0.35 + 0.15 × 0.25 |
| **Decision score** | **0.174** | The higher of 0.058 and 0.174: `REVIEW`, shown as Borderline |

The model alone would have given a positive result. The rules and policies made it stricter.

The API also returns a `confidence` value between 0.30 and 0.99. It measures how closely the model, the rules and the policies agree. It is not the probability that the decision is right.

</details>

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

<details>
<summary><b>Training settings</b></summary>

| Setting | Value |
| --- | --- |
| Trees, learning rate, leaves | 400, 0.04, 31 |
| Minimum samples per leaf | 100 |
| Column and row sampling | 0.7, 0.8 |
| L2 regularization | 3 |
| Risk never falls when these rise | credit / income, installment / income, open loans, late installment share |
| Risk never rises when this rises | years in job |
| Validation | Stratified 5-fold; the final model is then trained on all rows |

Missing values stay missing, and LightGBM handles them. For example, someone with no installments in the last 12 months has an unknown late share, not zero.

</details>

---

## 🔍 Explainability (SHAP)

Each prediction is explained with TreeSHAP, computed by LightGBM itself (`pred_contrib=True`). A contribution shows how far an input pushed this applicant's estimate up or down, in log-odds.

```text
education:         -0.52   lowered the risk
employment_years:  +0.44   raised the risk
active_loans:      -0.20   lowered the risk
```

SHAP explains the model's probability only. It does not enter the decision score, and rules and policies are listed separately on the result page.

---

## 🧪 Earlier Experiments

These steps are in the notebooks and in `src/`. **They are not part of the running app.** The feature table they produce is still the training data of the current model.

| Step | Result |
| --- | --- |
| Seven related tables joined into one row per applicant | 307,511 rows, 217 model inputs |
| First LightGBM model | ROC-AUC 0.772 |
| Tuned with Optuna, 150 most important features | ROC-AUC 0.788 |
| Correlation above 0.95 removed, then the weakest SHAP features | 151 features, ROC-AUC 0.788 |

The last two were measured on the same 20% holdout set. The notebook does not record how the first one was measured. All three include external credit scores, so they cannot be compared directly with the 0.670 of the current model, which uses only what an applicant can know.

<details>
<summary><b>Feature engineering by table</b></summary>

| Table | Rows | Examples of features | Code in `src/features/` |
| --- | ---: | --- | --- |
| Applications | 307,511 | credit / income, installment / income, income per family member | `build_features.py` |
| Credit bureau | 1,716,428 | total debt, debt / credit, active loans | `build_bureau_features.py` |
| Bureau monthly status | 27,299,925 | late share in the last 3, 6 and 12 months, status trend | `build_bureau_balance_features.py` |
| Previous applications | 1,670,214 | approval and refusal rate, longest refusal streak | `build_previous_features.py` |
| Installment payments | 13,605,401 | average days late, late share, paid / due | `build_installment_features.py` |
| POS and cash loans | 10,001,358 | remaining installments, active contracts, days past due | `build_pos_cash_features.py` |
| Credit cards | 3,840,312 | limit use, balance trend, drawings | `build_credit_card_features.py` |

The strongest engineered features were remaining installments, installment / credit, total payments, debt / credit and the late payment share.

</details>

<details>
<summary><b>Notebooks and scripts</b></summary>

| File | Content |
| --- | --- |
| `notebooks/01_data_inventory.ipynb` | Target distribution, missing values |
| `notebooks/02_eda.ipynb` | Related tables, join checks |
| `notebooks/03_feature_engineering.ipynb` | Feature importance, pruning |
| `notebooks/04_model_training.ipynb` | Baseline feature importance |
| `notebooks/05_shap_analysis.ipynb` | SHAP analysis |
| `src/run_feature_pipeline.py` | Builds the feature table from the raw Kaggle files in `data/raw/` |
| `src/models/train_optuna.py` | 50 Optuna trials with 5-fold cross-validation |
| `src/models/train_catboost.py`, `blend_models.py` | CatBoost, and its average with LightGBM; no result is recorded |

The Optuna and CatBoost scripts need `optuna` and `catboost`, which are not in `requirements.txt`. The notebooks are in Turkish.

</details>

---

## 📚 Policy Retrieval (RAG)

Five short policy documents in `data/policies/` are embedded with `all-MiniLM-L6-v2`, searched with FAISS and ordered by a keyword score. Each retrieved policy is then applied with thresholds in code. With only five documents, all of them are retrieved every time; the structure is there so that more can be added.

| Step | What it does |
| --- | --- |
| 1. Load | Reads the Markdown files in `data/policies/` |
| 2. Chunk | Splits them into pieces of up to 300 characters with 50 overlapping |
| 3. Embed | Turns each piece into a normalized MiniLM vector |
| 4. Index | Stores the vectors in FAISS (`IndexFlatL2`, exact search), built once at startup |
| 5. Expand | Adds related words to the query, such as "salary" for income |
| 6. Search | Finds up to 10 nearest pieces |
| 7. Rerank | Orders them by a keyword score and keeps 5 |
| 8. Check | Compares the application with each policy's threshold in code |

<details>
<summary><b>Policy checks</b></summary>

| Policy | Passes when | Risk if not |
| --- | --- | ---: |
| Income | Net monthly income is at least 36,500 TL | 0.20 |
| Employment | Retired, or at least one year in the job | 0.20 |
| Credit | The loan is at most twice the yearly income | 0.30 |
| Family | At most five people in the household | 0.10 |
| Collateral | The applicant owns a home | 0.05 |

</details>

The minimum income is `MIN_MONTHLY_INCOME_TL` in `src/config/limits.py`. Keep it in sync with `data/policies/policy_income.md`.

---

## ⚠️ Limits

* The data is not from Turkey, and performance on Turkish applicants has not been measured.
* The information entered is not verified.
* The model uses inputs such as age and marital status. Fairness between groups has not been measured yet.
* Suggestions show how the estimate changes. They do not guarantee the same effect in real life.

---

## 🧰 Technology

| Area | Tools |
| --- | --- |
| Machine learning | LightGBM, scikit-learn, pandas, NumPy, TreeSHAP |
| Policy retrieval | sentence-transformers (MiniLM), FAISS |
| API | FastAPI, Uvicorn, Pydantic |
| Accounts and storage | SQLAlchemy, SQLite, optional PostgreSQL, Argon2 password hashing |
| Interface | Streamlit, Plotly |
| Tests | pytest |
| Earlier experiments | Optuna, CatBoost, SHAP, Jupyter |

---

## 📁 Project Structure

```text
creditguard-ai/
├── artifacts/        model and training record
├── data/policies/    policy documents
├── notebooks/        earlier experiments
├── src/
│   ├── api/          FastAPI application and accounts
│   ├── config/       limits, database, tables
│   ├── customer/     form schema, features, training, suggestions, simulator
│   ├── decision/     rules, policies, decision engine
│   ├── explainability/  TreeSHAP
│   ├── rag/          policy retrieval
│   ├── utils/        saving and reading results
│   └── features/, models/, data_pipeline/, preprocessing/ ...
│                     feature table and earlier experiments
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

73 tests cover the decision and risk limits, rules, policy loading and chunking, input checks, suggestions, the simulator, the legal term, accounts and saved results. Among them:

* Rules can make a result stricter, never looser.
* Risk never falls when the loan amount or installment grows.
* Suggestions and the simulator give the same score as a new assessment.
* A user sees only their own saved results.

---

## 🔌 API

| Endpoint | Who | Purpose |
| --- | --- | --- |
| `POST /predict` | Everyone | Evaluate; nothing is stored |
| `POST /simulate` | Everyone | Risk by loan amount, and the highest amount with a positive result |
| `POST /applications` | Signed in | Evaluate and save |
| `GET /applications` | Signed in | Own saved results |
| `POST /auth/register`, `/auth/login`, `/auth/logout` | Everyone | Account and session (8 hours) |

Passwords are stored as Argon2 hashes, and session tokens as SHA-256 hashes.

<details>
<summary><b>Example request and response</b></summary>

`POST /predict`

```json
{
  "monthly_income": 45000,
  "credit_amount": 300000,
  "monthly_payment": 15000,
  "age": 30,
  "education": "higher",
  "marital_status": "married",
  "household_size": 3,
  "children": 1,
  "employment_status": "employed",
  "employment_years": 0.5,
  "housing": "rented",
  "owns_home": false,
  "owns_car": true,
  "active_loans": 1,
  "installments_12m": 12,
  "late_installments_12m": 0
}
```

Response, shortened:

```json
{
  "risk_score": 0.0579,
  "risk_level": "MEDIUM",
  "decision": { "status": "REVIEW", "risk_level": "MEDIUM", "reason": "The result is borderline, ..." },
  "confidence": 0.8789,
  "triggered_rules": [
    { "name": "High Payment Burden", "score": 15, "message": "The installment is above 30% of monthly income." },
    { "name": "Insufficient Employment", "score": 20, "message": "Less than one year in the current job." }
  ],
  "matched_policies": [
    { "policy": "Employment Policy", "status": "FAIL", "message": "Less than one year in the job, or not working." }
  ],
  "audit": { "model_score": 0.0579, "business_score": 0.35, "policy_score": 0.25, "final_score": 0.1743, "decision_score": 0.1743 },
  "explanations": ["education: impact -0.5203", "employment_years: impact 0.4389"],
  "suggestions": [
    { "kind": "payment", "changes": { "monthly_payment": 13000 }, "decision": "REVIEW", "risk_score": 0.1293, "improves": false }
  ],
  "term": { "months": 20, "max_months": 24, "over_limit": false, "min_payment": 12500 }
}
```

`risk_score` is the model's probability. The decision uses `audit.decision_score`.

</details>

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
