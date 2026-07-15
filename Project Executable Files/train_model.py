"""
train_model.py
---------------
Credit Card Approval Prediction - full ML pipeline

Epics covered:
  1. Data Collection            -> load application_record.csv, credit_record.csv
  2. Visualizing & Analysing    -> univariate / multivariate / descriptive analysis
  3. Data Pre-Processing        -> duplicates, missing values, cleaning, feature
                                    engineering, encoding, merge
  4. Model Building             -> Logistic Regression, Random Forest,
                                    Decision Tree, XGBoost (Gradient Boosting) +
                                    comparison + saving the best model
Run:
    python train_model.py
Outputs:
    model.pkl        -> best trained model (pickle)
    encoders.pkl      -> dict of LabelEncoders for each categorical column
    model_columns.pkl -> exact column order expected by the model
    plots/*.png       -> EDA plots
"""

import os
import pickle
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                              confusion_matrix, f1_score)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

os.makedirs("plots", exist_ok=True)

# =================================================================
# EPIC 1 & 2: DATA COLLECTION + VISUALIZATION / ANALYSIS
# =================================================================
print("=" * 60)
print("STEP 1: Loading dataset")
print("=" * 60)

app = pd.read_csv("data/application_record.csv")
credit = pd.read_csv("data/credit_record.csv")

print("application_record shape:", app.shape)
print("credit_record shape:", credit.shape)
print(app.head())
print(app.info())

print("\n" + "=" * 60)
print("STEP 2: Univariate Analysis")
print("=" * 60)
print(app["OCCUPATION_TYPE"].value_counts())

plt.figure(figsize=(10, 5))
sns.countplot(data=app, y="OCCUPATION_TYPE",
              order=app["OCCUPATION_TYPE"].value_counts().index)
plt.title("Applicant Distribution by Occupation Type")
plt.tight_layout()
plt.savefig("plots/univariate_occupation_type.png")
plt.close()

plt.figure(figsize=(6, 5))
sns.countplot(data=app, x="NAME_INCOME_TYPE")
plt.xticks(rotation=30)
plt.title("Applicant Distribution by Income Type")
plt.tight_layout()
plt.savefig("plots/univariate_income_type.png")
plt.close()

print("\n" + "=" * 60)
print("STEP 3: Multivariate Analysis (correlation heatmap)")
print("=" * 60)
numeric_cols = app.select_dtypes(include=[np.number])
corr = numeric_cols.corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm")
plt.title("Feature Correlation Heatmap")
plt.tight_layout()
plt.savefig("plots/multivariate_heatmap.png")
plt.close()

print("\n" + "=" * 60)
print("STEP 4: Descriptive Statistical Analysis")
print("=" * 60)
print(app.describe())

# =================================================================
# EPIC 3: DATA PRE-PROCESSING
# =================================================================
print("\n" + "=" * 60)
print("STEP 5: Removing duplicate records")
print("=" * 60)
before = app.shape[0]
app = app.drop_duplicates(subset="ID", keep="first")
print(f"Removed {before - app.shape[0]} duplicate applicant rows")

print("\n" + "=" * 60)
print("STEP 6: Handling missing values")
print("=" * 60)
print(app.isnull().sum())
print(app.isnull().mean())

# OCCUPATION_TYPE has nulls but isn't required for final training -> drop it
app = app.drop(columns=["OCCUPATION_TYPE"])
print("Remaining missing values after dropping OCCUPATION_TYPE:")
print(app.isnull().sum())


def data_cleaning(df):
    """Clean and transform the raw applicant dataframe."""
    df = df.copy()

    # combine family members + children into a single dependency feature
    df["FAMILY_MEMBERS"] = df["CNT_FAM_MEMBERS"]
    df = df.drop(columns=["CNT_CHILDREN", "CNT_FAM_MEMBERS"], errors="ignore")

    # drop columns not useful for prediction
    df = df.drop(columns=["FLAG_MOBIL"], errors="ignore")

    # DAYS_BIRTH / DAYS_EMPLOYED are negative in the raw data -> make positive
    df["DAYS_BIRTH"] = df["DAYS_BIRTH"].abs()
    # employed-days sentinel for pensioners (large positive number) -> cap at 0
    df["DAYS_EMPLOYED"] = df["DAYS_EMPLOYED"].apply(lambda x: 0 if x > 0 else abs(x))

    return df


print("\n" + "=" * 60)
print("STEP 7: Data cleaning & feature engineering")
print("=" * 60)
app_clean = data_cleaning(app)
print(app_clean.head())

# ---- Credit record feature engineering ----
print("\n" + "=" * 60)
print("STEP 8: Credit record feature engineering (open_month, end_month, window, STATUS)")
print("=" * 60)

credit_grouped = credit.groupby("ID").agg(
    open_month=("MONTHS_BALANCE", "min"),
    end_month=("MONTHS_BALANCE", "max"),
).reset_index()
credit_grouped["window"] = credit_grouped["end_month"] - credit_grouped["open_month"] + 1

# EMI_PAID_OFF  -> count of months paid on time ('C')
# EMI_PASTDUES  -> count of months overdue (status codes '1'-'5')
# NUMBER_OF_LOANS -> total number of loan-months on record ('X' = no loan that month, excluded)
paid_off = credit[credit["STATUS"] == "C"].groupby("ID").size().rename("EMI_PAID_OFF")
pastdues = credit[credit["STATUS"].isin(["1", "2", "3", "4", "5"])].groupby("ID").size().rename("EMI_PASTDUES")
num_loans = credit[credit["STATUS"] != "X"].groupby("ID").size().rename("NUMBER_OF_LOANS")

credit_features = credit_grouped.merge(paid_off, on="ID", how="left") \
                                 .merge(pastdues, on="ID", how="left") \
                                 .merge(num_loans, on="ID", how="left")
credit_features[["EMI_PAID_OFF", "EMI_PASTDUES", "NUMBER_OF_LOANS"]] = \
    credit_features[["EMI_PAID_OFF", "EMI_PASTDUES", "NUMBER_OF_LOANS"]].fillna(0)

# ---- Convert multi-class STATUS history into a binary approval label ----
# Rule: any applicant with 2+ severely overdue months (status 2-5) or a
# pastdue ratio above 20% -> NOT APPROVED (0); everyone else -> APPROVED (1)
def label_applicant(row):
    if row["EMI_PASTDUES"] >= 2:
        return 0
    if row["NUMBER_OF_LOANS"] > 0 and (row["EMI_PASTDUES"] / row["NUMBER_OF_LOANS"]) > 0.2:
        return 0
    return 1


credit_features["TARGET"] = credit_features.apply(label_applicant, axis=1)
print(credit_features["TARGET"].value_counts())

print("\n" + "=" * 60)
print("STEP 9: Merging applicant details with credit history")
print("=" * 60)
data = app_clean.merge(credit_features, on="ID", how="inner")
print("Merged dataset shape:", data.shape)

print("\n" + "=" * 60)
print("STEP 10: Encoding categorical variables (LabelEncoder)")
print("=" * 60)
categorical_cols = [
    "CODE_GENDER", "FLAG_OWN_CAR", "FLAG_OWN_REALTY",
    "NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE",
]

encoders = {}
for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col].astype(str))
    encoders[col] = le

print(data.head())

# =================================================================
# EPIC 4: MODEL BUILDING
# =================================================================
print("\n" + "=" * 60)
print("STEP 11: Train / test split")
print("=" * 60)

feature_cols = [
    "CODE_GENDER", "FLAG_OWN_CAR", "FLAG_OWN_REALTY",
    "AMT_INCOME_TOTAL", "NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE",
    "DAYS_BIRTH", "DAYS_EMPLOYED", "FAMILY_MEMBERS",
    "EMI_PAID_OFF", "EMI_PASTDUES", "NUMBER_OF_LOANS",
]

X = data[feature_cols]
y = data["TARGET"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print("Train shape:", X_train.shape, " Test shape:", X_test.shape)


def evaluate_model(name, model, X_test, y_test):
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    f1 = f1_score(y_test, preds, zero_division=0)
    print(f"\n--- {name} ---")
    print("Accuracy:", round(acc, 4))
    print("F1 Score:", round(f1, 4))
    print(confusion_matrix(y_test, preds))
    print(classification_report(y_test, preds, zero_division=0))
    return acc, f1


results = {}

print("\n" + "=" * 60)
print("STEP 12: Logistic Regression")
print("=" * 60)
log_reg = LogisticRegression(max_iter=1000)
log_reg.fit(X_train, y_train)
results["Logistic Regression"] = (log_reg, *evaluate_model("Logistic Regression", log_reg, X_test, y_test))

print("\n" + "=" * 60)
print("STEP 13: Random Forest")
print("=" * 60)
rf = RandomForestClassifier(n_estimators=200, random_state=42)
rf.fit(X_train, y_train)
results["Random Forest"] = (rf, *evaluate_model("Random Forest", rf, X_test, y_test))

print("\n" + "=" * 60)
print("STEP 14: Decision Tree")
print("=" * 60)
dt = DecisionTreeClassifier(random_state=42)
dt.fit(X_train, y_train)
results["Decision Tree"] = (dt, *evaluate_model("Decision Tree", dt, X_test, y_test))

print("\n" + "=" * 60)
print("STEP 15: Gradient Boosting (XGBoost-style)")
print("=" * 60)
gb = GradientBoostingClassifier(random_state=42)
gb.fit(X_train, y_train)
results["Gradient Boosting"] = (gb, *evaluate_model("Gradient Boosting", gb, X_test, y_test))

# =================================================================
# STEP 16: Compare models & save the best one
# =================================================================
print("\n" + "=" * 60)
print("STEP 16: Model comparison")
print("=" * 60)
comparison = pd.DataFrame({
    "Model": list(results.keys()),
    "Accuracy": [v[1] for v in results.values()],
    "F1 Score": [v[2] for v in results.values()],
}).sort_values("F1 Score", ascending=False)
print(comparison.to_string(index=False))

plt.figure(figsize=(7, 5))
sns.barplot(data=comparison, x="Model", y="F1 Score")
plt.xticks(rotation=20)
plt.title("Model Comparison (F1 Score)")
plt.tight_layout()
plt.savefig("plots/model_comparison.png")
plt.close()

best_model_name = comparison.iloc[0]["Model"]
best_model = results[best_model_name][0]
print(f"\nBest model: {best_model_name}")

with open("model.pkl", "wb") as f:
    pickle.dump(best_model, f)

with open("encoders.pkl", "wb") as f:
    pickle.dump(encoders, f)

with open("model_columns.pkl", "wb") as f:
    pickle.dump(feature_cols, f)

print("\nSaved model.pkl, encoders.pkl, model_columns.pkl")
print("Done.")
