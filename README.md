# ShelfSense – Live Inventory & Restock Assistant

ShelfSense is a beginner-friendly inventory management application built with Python and Streamlit. It provides a visual interface in your browser without requiring HTML, CSS, or JavaScript.

## What you can do

- View inventory metrics and all products.
- Add products with a unique SKU.
- Update product details and stock quantities.
- Delete products.
- Identify products at or below their reorder level.
- Estimate days of stock remaining.
- Calculate suggested reorder quantities for a 30-day target and estimated restock costs.

## Technology

- Python
- Streamlit (interactive app interface)
- SQLite (local database)
- SQLAlchemy (database operations)
- Pandas (inventory table display)

## Run on Windows

Open a terminal in this project folder and run:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Streamlit will open the app in your browser. If it does not, visit:

http://localhost:8501

## Run on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## How recommendations work

- Estimated days left = current stock / average daily sales.
- 30-day target stock = average daily sales × 30, rounded up.
- Suggested order = max(0, 30-day target stock − current stock).
- Estimated restock cost = suggested order × unit cost.

These are simple estimates based on the average daily sales entered by the user. They are not machine-learning predictions.

## Project structure

```text
ShelfSense_Live_App/
├── app/
│   ├── __init__.py
│   ├── database.py
│   └── models.py
├── streamlit_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

The SQLite database `shelfsense.db` is created automatically and stores your local inventory. It is excluded from Git by `.gitignore`.

## GitHub

Create a new GitHub repository, then run these commands in the project folder:

```bash
git init
git add .
git commit -m "Build ShelfSense inventory management app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ShelfSense.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.
