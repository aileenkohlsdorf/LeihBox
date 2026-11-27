# LeihBox – Geräteausleihe

Webanwendung zur Ausleihe von Schul-Hardware.
Backend: Python/FastAPI mit PostgreSQL · Frontend: Vue 3 + TypeScript.
Alles läuft lokal auf dem eigenen Rechner (localhost), ein Server wird nicht gebraucht.

```
leihbox/
├── backend/    FastAPI, SQLModel, JWT, Tests (pytest)
├── frontend/   Vue 3, Vite, Tests (Vitest)
└── .github/    CI: Tests und Sicherheits-Scans bei jedem Push
```

## Backend starten

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            
pip install -r requirements.txt
copy .env.example .env            
python -m app.database.init_db    # Tabellen anlegen
uvicorn app.main:app --reload     # http://localhost:8000, API-Doku unter /docs
```

**Admin anlegen:** Normal über die Webseite registrieren, dann:

```bash
python -m app.database.create_admin admin@schule.de
```

**Bestehende Datenbank:** Geräte haben jetzt ein Icon, das der Admin beim Anlegen auswählt. Wenn die Tabelle `device` schon existiert,
einmal ausführen (oder die Tabellen neu anlegen):

```sql
ALTER TABLE device ADD COLUMN icon VARCHAR NOT NULL DEFAULT 'laptop';
```

## Frontend starten

```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173
```

Das Backend muss dabei laufen. Vite leitet `/auth`, `/devices` und `/loans` an Port 8000 weiter.

## Tests

```bash
cd backend  && python -m pytest --cov=app
cd frontend && npm test
```

Details zur Teststrategie: `TESTSTRATEGIE.md`.
