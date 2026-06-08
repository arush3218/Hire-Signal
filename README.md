# HireSignal

HireSignal is a market intelligence dashboard that aggregates job postings from free APIs and HTML fallbacks, extracts skills and roles, computes weekly aggregates, and visualizes trends.

Quick start (backend):

```powershell
python -m pip install -r backend/requirements.txt
# start Postgres
docker-compose up -d
# create tables
python -c "from backend.database import Base, engine; Base.metadata.create_all(bind=engine)"
# start backend
uvicorn backend.main:app --reload --port 8000
```

Quick start (frontend):

```bash
cd frontend
npm install
npm run dev
```

API: The backend exposes `/api/overview` and other endpoints used by the frontend.
