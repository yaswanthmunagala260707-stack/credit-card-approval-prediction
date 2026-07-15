"""
generate_data.py
-----------------
Generates synthetic data that matches the schema of the real Kaggle
"Credit Card Approval Prediction" dataset (application_record.csv +
credit_record.csv), so the rest of the pipeline can be developed and
tested end-to-end without needing internet access.

IMPORTANT: Before your final submission, replace these two files with
the REAL dataset downloaded from Kaggle:
https://www.kaggle.com/datasets/rikdifos/credit-card-approval-prediction

Just drop the real application_record.csv and credit_record.csv into
the data/ folder (same column names) and re-run train_model.py -- no
other code changes are needed.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N_APPLICANTS = 5000

# ---------------------------------------------------------------
# 1. application_record.csv
# ---------------------------------------------------------------
ids = np.arange(5001711, 5001711 + N_APPLICANTS)

gender = np.random.choice(["M", "F"], size=N_APPLICANTS, p=[0.42, 0.58])
own_car = np.random.choice(["Y", "N"], size=N_APPLICANTS, p=[0.4, 0.6])
own_realty = np.random.choice(["Y", "N"], size=N_APPLICANTS, p=[0.65, 0.35])
cnt_children = np.random.choice([0, 1, 2, 3, 4], size=N_APPLICANTS,
                                 p=[0.55, 0.22, 0.16, 0.05, 0.02])

income_total = np.round(np.random.lognormal(mean=11.2, sigma=0.5, size=N_APPLICANTS), 0)

income_type = np.random.choice(
    ["Working", "Commercial associate", "Pensioner", "State servant", "Student"],
    size=N_APPLICANTS, p=[0.52, 0.23, 0.17, 0.07, 0.01]
)

education_type = np.random.choice(
    ["Secondary / secondary special", "Higher education", "Incomplete higher",
     "Lower secondary", "Academic degree"],
    size=N_APPLICANTS, p=[0.65, 0.25, 0.06, 0.03, 0.01]
)

family_status = np.random.choice(
    ["Married", "Single / not married", "Civil marriage", "Separated", "Widow"],
    size=N_APPLICANTS, p=[0.65, 0.14, 0.09, 0.07, 0.05]
)

housing_type = np.random.choice(
    ["House / apartment", "With parents", "Municipal apartment",
     "Rented apartment", "Office apartment", "Co-op apartment"],
    size=N_APPLICANTS, p=[0.88, 0.05, 0.03, 0.02, 0.01, 0.01]
)

days_birth = -np.random.randint(20 * 365, 65 * 365, size=N_APPLICANTS)
days_employed = np.where(
    income_type == "Pensioner",
    np.random.randint(365000, 366000, size=N_APPLICANTS),  # pensioners: sentinel positive value in real data
    -np.random.randint(0, 40 * 365, size=N_APPLICANTS)
)

flag_mobil = np.ones(N_APPLICANTS, dtype=int)
flag_work_phone = np.random.choice([0, 1], size=N_APPLICANTS, p=[0.77, 0.23])
flag_phone = np.random.choice([0, 1], size=N_APPLICANTS, p=[0.72, 0.28])
flag_email = np.random.choice([0, 1], size=N_APPLICANTS, p=[0.9, 0.1])

occupation_type = np.random.choice(
    ["Laborers", "Core staff", "Sales staff", "Managers", "Drivers",
     "High skill tech staff", "Accountants", "Medicine staff", np.nan],
    size=N_APPLICANTS,
    p=[0.19, 0.14, 0.12, 0.11, 0.09, 0.07, 0.06, 0.06, 0.16]
)

cnt_fam_members = (cnt_children + np.random.choice([1, 2], size=N_APPLICANTS, p=[0.35, 0.65])).astype(float)

application_record = pd.DataFrame({
    "ID": ids,
    "CODE_GENDER": gender,
    "FLAG_OWN_CAR": own_car,
    "FLAG_OWN_REALTY": own_realty,
    "CNT_CHILDREN": cnt_children,
    "AMT_INCOME_TOTAL": income_total,
    "NAME_INCOME_TYPE": income_type,
    "NAME_EDUCATION_TYPE": education_type,
    "NAME_FAMILY_STATUS": family_status,
    "NAME_HOUSING_TYPE": housing_type,
    "DAYS_BIRTH": days_birth,
    "DAYS_EMPLOYED": days_employed,
    "FLAG_MOBIL": flag_mobil,
    "FLAG_WORK_PHONE": flag_work_phone,
    "FLAG_PHONE": flag_phone,
    "FLAG_EMAIL": flag_email,
    "OCCUPATION_TYPE": occupation_type,
    "CNT_FAM_MEMBERS": cnt_fam_members,
})

# a few intentional duplicate rows, like real-world data
dupes = application_record.sample(30, random_state=1)
application_record = pd.concat([application_record, dupes], ignore_index=True)

application_record.to_csv("application_record.csv", index=False)

# ---------------------------------------------------------------
# 2. credit_record.csv
# ---------------------------------------------------------------
# For each applicant, generate a random number of monthly credit records
# with a STATUS code: 'C' = paid off that month, 'X' = no loan that month,
# '0'-'5' = days past due bucket (0 = 1-29 days ... 5 = written off / 150+)
rows = []
status_pool_good = ["C", "C", "C", "X", "0"]
status_pool_risky = ["0", "1", "2", "3", "4", "5", "C"]

for _id in ids:  # only original (non-duplicated) IDs get credit history
    n_months = np.random.randint(3, 30)
    risky = np.random.rand() < 0.18  # ~18% of applicants have risky history
    pool = status_pool_risky if risky else status_pool_good
    for m in range(n_months):
        months_balance = -m
        status = np.random.choice(pool)
        rows.append((_id, months_balance, status))

credit_record = pd.DataFrame(rows, columns=["ID", "MONTHS_BALANCE", "STATUS"])
credit_record.to_csv("credit_record.csv", index=False)

print("Generated application_record.csv:", application_record.shape)
print("Generated credit_record.csv:", credit_record.shape)
