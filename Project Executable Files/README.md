# Credit Card Approval Prediction

An end-to-end machine learning system that automates credit card approval
decisions. Applicant financial and demographic data is fed into a trained
classifier (Logistic Regression / Random Forest / Decision Tree / Gradient
Boosting) which predicts **Approved** or **Rejected**, served through a
Flask web app.

## Project Structure
```
credit-card-approval-prediction/
├── data/
│   ├── generate_data.py        # generates synthetic sample data (see note below)
│   ├── application_record.csv  # applicant demographic/financial data
│   └── credit_record.csv       # monthly credit payment status history
├── plots/                      # EDA plots (created by train_model.py)
├── templates/
│   ├── home.html
│   ├── index.html
│   └── result.html
├── static/
│   └── style.css
├── train_model.py              # full ML pipeline (EDA -> preprocessing -> training -> save)
├── app.py                      # Flask web application
├── deploy_watson.py            # optional IBM Watson ML cloud deployment
├── requirements.txt
├── model.pkl                   # trained model (generated)
├── encoders.pkl                # LabelEncoders for categorical fields (generated)
├── model_columns.pkl           # exact feature order expected by the model (generated)
└── README.md
```

## ⚠️ About the dataset
`data/generate_data.py` creates **synthetic** data with the same schema as
the real Kaggle dataset *"Credit Card Approval Prediction"* by rikdifos
(`application_record.csv` + `credit_record.csv`), so the whole pipeline
runs out of the box without needing an internet connection.

**Before final submission, replace the two CSVs in `data/` with the real
dataset** downloaded from Kaggle:
https://www.kaggle.com/datasets/rikdifos/credit-card-approval-prediction

No code changes are needed — just re-run `train_model.py` once the real
CSVs are in place; the column names match.

## How to run

1. **Create environment & install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **(Optional) Regenerate synthetic data**
   ```bash
   cd data
   python generate_data.py
   cd ..
   ```

3. **Train the model** (runs EDA, cleaning, feature engineering, trains
   4 classifiers, compares them, and saves the best one)
   ```bash
   python train_model.py
   ```
   Outputs `model.pkl`, `encoders.pkl`, `model_columns.pkl`, and EDA plots
   in `plots/`.

4. **Run the Flask app**
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000/ in your browser.

5. **(Optional) Deploy to IBM Watson Machine Learning**
   Fill in your IBM Cloud credentials in `deploy_watson.py`, then:
   ```bash
   python deploy_watson.py
   ```

## Pipeline Summary

| Stage | What happens |
|---|---|
| Data Collection | Load `application_record.csv` + `credit_record.csv` |
| EDA | Univariate (occupation/income distributions), multivariate (correlation heatmap), descriptive stats |
| Pre-processing | Drop duplicates, handle missing `OCCUPATION_TYPE`, `abs()` on `DAYS_BIRTH`/`DAYS_EMPLOYED`, combine family features |
| Feature Engineering | Derive `EMI_PAID_OFF`, `EMI_PASTDUES`, `NUMBER_OF_LOANS`, `window` from monthly `STATUS` history; convert multi-class `STATUS` into a binary approval target |
| Encoding | `LabelEncoder` on categorical columns |
| Modeling | Logistic Regression, Random Forest, Decision Tree, Gradient Boosting — compared on Accuracy & F1, best one saved |
| Deployment | Flask web app (`home.html` → `index.html` → `result.html`); optional IBM Watson ML cloud deployment |

## Files to push to GitHub
Push the entire `credit-card-approval-prediction/` folder **except**:
- Don't commit large/generated artifacts you don't need in version control if your repo has a size limit — but `model.pkl` is small here and fine to include so graders can run `app.py` immediately without retraining.
- Add a `.gitignore` for `__pycache__/`, `.ipynb_checkpoints/`, and your own `venv/`.

Recommended `git` commands:
```bash
cd credit-card-approval-prediction
git init
git add .
git commit -m "Credit Card Approval Prediction - full ML pipeline + Flask app"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```
