# Credit Card Approval Prediction

AI/ML internship project repository, following the SmartBridge / SmartInternz
8-phase deliverable structure.

## ⚠️ Before you push — 2 things to personalize

1. **Team ID & member names**: open `generate_docs.py` and set `TEAM_ID` and
   `TEAM_MEMBERS` at the top, then re-run `python3 generate_docs.py` to
   regenerate all 22 PDFs with your real details (currently placeholders).
2. **Real dataset**: `Project Executable Files/data/` currently contains
   **synthetic** data matching the real Kaggle schema, so the whole pipeline
   runs out-of-the-box. Swap in the real
   [Kaggle "Credit Card Approval Prediction" dataset](https://www.kaggle.com/datasets/rikdifos/credit-card-approval-prediction)
   before final submission and re-run `train_model.py` — see the README
   inside that folder for details.

## Repository Structure

```
├── 1. Brainstorming & Ideation/        (3 filled PDFs)
├── 2. Requirement Analysis/            (4 filled PDFs)
├── 3. Project Design Phase/            (3 filled PDFs)
├── 4. Project Planning Phase/          (1 filled PDF)
├── 5. Project Development Phase/       (3 filled PDFs)
├── 6.Project Testing/                  (1 filled PDF)
├── 7.Project Documentation/            (2 filled PDFs)
├── 8.Project Demonstration/            (5 filled PDFs)
├── Project Executable Files/           <- ALL THE ACTUAL CODE
│   ├── data/                           synthetic + real-dataset instructions
│   ├── templates/                      home.html, index.html, result.html
│   ├── static/style.css
│   ├── train_model.py                  full ML pipeline (EDA -> 4 models -> save best)
│   ├── app.py                          Flask web app
│   ├── deploy_watson.py                IBM Watson ML deployment script
│   ├── model.pkl / encoders.pkl / model_columns.pkl   (trained artifacts)
│   ├── requirements.txt
│   └── README.md                       detailed run instructions
├── assets/                             diagram images used inside the PDFs
├── doc_builder.py                      helper used to generate the PDFs
├── generate_docs.py                    regenerates all 22 PDFs (edit team info here)
├── make_diagrams.py                    regenerates the DFD / architecture images
└── README.md                           this file
```

## Quick start (run the actual project)

```bash
cd "Project Executable Files"
pip install -r requirements.txt
python train_model.py     # trains & saves the best model
python app.py              # http://127.0.0.1:5000/
```

## Push to GitHub

```bash
git init
git add .
git commit -m "Credit Card Approval Prediction - full deliverables + code"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

`model.pkl` is ~1.2 MB, well under GitHub's file size limits, so it's safe
to commit directly.
