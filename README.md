# ndb-eauction

Online auction platform: MongoDB (main store), Redis (cache, sessions, locks), Elasticsearch (search), ClickHouse (analytics).

## Structure

```
backend/          Python API
  app/
    main.py       app entry point
    config.py     connection settings (env vars)
    routes/       API endpoints
    services/     business logic
    db/           database clients
    models/       data schemas
  tests/
frontend/         plain HTML/CSS/JS client
docker/           database init scripts
docs/             task description, API docs
docker-compose.yml
```

## Running

```bash
# databases
docker compose up -d

# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload    # API docs at http://localhost:8000/docs

# frontend: open frontend/index.html, or
python -m http.server 5500 -d frontend
```
