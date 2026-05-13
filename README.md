# DNA Risk Dashboard (dissertation artefact)

Local web dashboard for **predicting outpatient appointment no-shows (DNAs)** with machine learning, plus demo **agents** (prediction, reminders, dispatcher). This repository holds **application code only** (no thesis Word/PDF files).

- **Repository:** [github.com/pgsohail/dissertation](https://github.com/pgsohail/dissertation)

---

## What this project does

- **Prediction agent:** loads the latest trained model and scores appointments (risk score + low / medium / high band).
- **Reminder agent:** builds a **planned** reminder schedule from risk (demo; no real SMS/email).
- **Dispatcher agent:** marks due reminders as **sent** in the database (demo sender).

---

## Stack

- **Backend:** Python 3, Flask, SQLite, SQLAlchemy, JWT auth.
- **ML:** scikit-learn (Logistic Regression, Random Forest) + XGBoost; best model chosen by **F1** on a held-out split.
- **Frontend:** React (Vite), React Router, Chart.js.

---

## Prerequisites

- Python 3.11+ recommended (3.13 works if dependencies install cleanly).
- Node.js 18+ and npm.

---

## Quick start (two terminals)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.cli init-db
python -m app.cli seed-users
python -m app.cli download-data
python -m app.cli build-dataset
python -m app.cli train-model
python -m app.cli run-server
```

- API base URL: `http://127.0.0.1:5000/api`
- Opening `http://127.0.0.1:5000/` shows a short note that the UI is the Vite app, not this port.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

- Open the URL Vite prints (usually `http://localhost:5173`).
- Optional: create `frontend/.env` with `VITE_API_BASE=http://127.0.0.1:5000/api` if the API runs elsewhere.

---

## Demo users (after `seed-users`)

| Username    | Password        | Role        | Notes |
|------------|-----------------|-------------|--------|
| `admin`    | `admin123`      | `admin`     | Run agents/train; full API access. |
| `scheduler` | `scheduler123` | `scheduler` | Operational views + reminders. |
| `analyst`  | `analyst123`    | `analyst`   | Analytics + simulations; no reminder API. |

---

## Useful CLI (headless)

```bash
cd backend && source .venv/bin/activate
python -m app.cli run-agents    # prediction + reminder only (no dispatcher)
```

Use the **Agents** page in the UI (as **admin**) to run **dispatcher**, **train**, or **all** jobs.

---

## Repository layout

- `backend/` — Flask app, CLI, ML training, agents, API.
- `frontend/` — React dashboard.
- `data/` — cached public inputs used by the data pipeline (small HTML artefacts may be present).
- `scripts/` — optional helper scripts.

Thesis and Word documents are **not** tracked (see `.gitignore`).

---

## Licence / academic use

Built for a masters dissertation prototype. Not intended as a production NHS deployment without full governance, security review, and integration with real systems.
