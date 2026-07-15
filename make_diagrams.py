import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Rectangle, Ellipse

def box(ax, x, y, w, h, text, fc="#e8f0fe", ec="#1e2a3a"):
    r = Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.5)
    ax.add_patch(r)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=9, wrap=True)

def arrow(ax, x1, y1, x2, y2, text=""):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, color="#333")
    ax.add_patch(a)
    if text:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.15, text, ha="center", fontsize=7.5, color="#333")

# ---------------- DFD (Level 0/1) ----------------
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")

# external entities
e1 = Ellipse((1, 5), 1.8, 0.9, facecolor="#fff3cd", edgecolor="#333")
ax.add_patch(e1); ax.text(1, 5, "Applicant /\nBank Staff", ha="center", va="center", fontsize=8)

box(ax, 3.2, 4.5, 2.4, 1, "1.0\nCollect Applicant\n& Credit Data")
box(ax, 6.4, 4.5, 2.4, 1, "2.0\nPreprocess &\nFeature Engineer")
box(ax, 6.4, 2.6, 2.4, 1, "3.0\nML Model\nPrediction")
box(ax, 3.2, 2.6, 2.4, 1, "4.0\nDisplay\nResult")

d1 = Rectangle((3.4, 0.6), 3.2, 0.7, facecolor="#e2f0d9", edgecolor="#333")
ax.add_patch(d1); ax.text(5, 0.95, "D1: Applicant / Credit History DB", ha="center", va="center", fontsize=8)

d2 = Rectangle((7.2, 0.6), 2.2, 0.7, facecolor="#e2f0d9", edgecolor="#333")
ax.add_patch(d2); ax.text(8.3, 0.95, "D2: Trained Model", ha="center", va="center", fontsize=8)

arrow(ax, 1.9, 5, 3.2, 5, "form input")
arrow(ax, 5.6, 5, 6.4, 5, "raw fields")
arrow(ax, 7.6, 4.5, 7.6, 3.6, "clean features")
arrow(ax, 6.4, 3.1, 5.6, 3.1, "prediction")
arrow(ax, 3.2, 3.1, 1.9, 4.6, "approve/reject")
arrow(ax, 5, 2.6, 5, 1.3, "store record")
arrow(ax, 7.6, 2.6, 8.3, 1.3, "load model")

plt.tight_layout()
plt.savefig("assets/data_flow_diagram.png", dpi=150)
plt.close()

# ---------------- Architecture ----------------
fig, ax = plt.subplots(figsize=(9, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")

box(ax, 1, 6.4, 8, 1, "Presentation Layer\nHTML / CSS (home.html, index.html, result.html)", "#dbeafe")
arrow(ax, 5, 6.4, 5, 5.6)
box(ax, 1, 4.6, 8, 1, "Application Layer\nFlask (app.py) - routing, request handling, prediction orchestration", "#fef3c7")
arrow(ax, 5, 4.6, 5, 3.8)
box(ax, 1, 2.8, 3.6, 1, "ML Layer\nLogistic Regression / Random Forest\n/ Decision Tree / Gradient Boosting", "#d1fae5")
box(ax, 5.4, 2.8, 3.6, 1, "Model Artifacts\nmodel.pkl, encoders.pkl,\nmodel_columns.pkl", "#d1fae5")
arrow(ax, 3.6, 3.3, 5.4, 3.3)
arrow(ax, 3, 2.8, 3, 2.0)
box(ax, 1, 1.0, 8, 1, "Cloud Deployment Layer (optional)\nIBM Watson Machine Learning - scoring endpoint / REST API", "#ede9fe")

plt.tight_layout()
plt.savefig("assets/solution_architecture.png", dpi=150)
plt.close()

print("diagrams created")
