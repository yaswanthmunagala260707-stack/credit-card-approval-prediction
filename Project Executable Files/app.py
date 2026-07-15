"""
app.py
------
Flask web application for the Credit Card Approval Prediction project.
Loads the trained model + encoders and serves:
  /            -> home page (project overview)
  /predict     -> prediction form (GET) and prediction handling (POST)
  /result      -> shows the prediction result
Run:
    python app.py
Then open http://127.0.0.1:5000/ in your browser.
"""

import pickle

import numpy as np
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

# ---------------------------------------------------------------
# Load trained model, encoders, and column order
# ---------------------------------------------------------------
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

with open("encoders.pkl", "rb") as f:
    encoders = pickle.load(f)

with open("model_columns.pkl", "rb") as f:
    model_columns = pickle.load(f)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/predict", methods=["GET"])
def predict_form():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    form = request.form

    gender = form.get("gender")
    own_car = form.get("own_car")
    own_realty = form.get("own_realty")
    income_total = float(form.get("income_total"))
    income_type = form.get("income_type")
    education_type = form.get("education_type")
    family_status = form.get("family_status")
    housing_type = form.get("housing_type")
    days_birth = float(form.get("days_birth"))
    days_employed = float(form.get("days_employed"))
    family_members = float(form.get("family_members"))
    emi_paid_off = float(form.get("emi_paid_off"))
    emi_pastdues = float(form.get("emi_pastdues"))
    number_of_loans = float(form.get("number_of_loans"))

    # encode categorical fields using the saved LabelEncoders
    def safe_encode(col, value):
        le = encoders[col]
        if value not in le.classes_:
            # unseen category at inference time -> fall back to the first known class
            return le.transform([le.classes_[0]])[0]
        return le.transform([value])[0]

    row = {
        "CODE_GENDER": safe_encode("CODE_GENDER", gender),
        "FLAG_OWN_CAR": safe_encode("FLAG_OWN_CAR", own_car),
        "FLAG_OWN_REALTY": safe_encode("FLAG_OWN_REALTY", own_realty),
        "AMT_INCOME_TOTAL": income_total,
        "NAME_INCOME_TYPE": safe_encode("NAME_INCOME_TYPE", income_type),
        "NAME_EDUCATION_TYPE": safe_encode("NAME_EDUCATION_TYPE", education_type),
        "NAME_FAMILY_STATUS": safe_encode("NAME_FAMILY_STATUS", family_status),
        "NAME_HOUSING_TYPE": safe_encode("NAME_HOUSING_TYPE", housing_type),
        "DAYS_BIRTH": abs(days_birth),
        "DAYS_EMPLOYED": abs(days_employed),
        "FAMILY_MEMBERS": family_members,
        "EMI_PAID_OFF": emi_paid_off,
        "EMI_PASTDUES": emi_pastdues,
        "NUMBER_OF_LOANS": number_of_loans,
    }

    X = pd.DataFrame([[row[col] for col in model_columns]], columns=model_columns)
    prediction = model.predict(X)[0]
    proba = model.predict_proba(X)[0][int(prediction)] if hasattr(model, "predict_proba") else None

    result_text = "APPROVED" if prediction == 1 else "REJECTED"
    confidence = f"{proba * 100:.1f}%" if proba is not None else "N/A"

    return render_template("result.html", result=result_text, confidence=confidence)


if __name__ == "__main__":
    app.run(debug=True)
