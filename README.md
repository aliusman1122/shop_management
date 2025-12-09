**Shop Management — Flask + Postgres/SQLite**

**Overview**
- Minimal shop-management app with Customers, Products, and Sales.
- Uses a DB adapter in `db.py` which prefers PostgreSQL when `.env` is provided, otherwise falls back to a local SQLite DB file.
- A lightweight Flask web UI is available in `webapp/` (Bootstrap-based templates).

**Prerequisites**
- Python 3.8+ installed
- Git (optional)
- Docker & Docker Compose (optional, for running Postgres locally)

Quick setup (Windows `cmd.exe`)
1. Create and activate a virtual environment:

```cmd
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```cmd
pip install -r requirements.txt
```

3. Copy the example env and edit if you want to use Postgres:

```cmd
copy .env.example .env
rem  (edit .env with your editor and set DB_* variables if using Postgres)
```

4. Run the app (development, uses SQLite by default if Postgres not configured):

```cmd
python webapp/app.py
```

5. Open the UI in your browser:

http://127.0.0.1:5000/

Using Postgres with Docker Compose (recommended for local development)
1. Start Postgres with the provided `docker-compose.yml`:

```cmd
docker-compose up -d
```

2. The `docker-compose.yml` uses the following defaults (see file):
- `POSTGRES_USER=shop_admin`
- `POSTGRES_PASSWORD=shop_pass_2024`
- `POSTGRES_DB=shop_management`

3. Copy `.env.example` to `.env` and update to point to the Compose Postgres service (host `localhost` or `127.0.0.1` on Windows, or `host.docker.internal` depending on Docker setup). Example `.env` values:

```
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=shop_management
DB_USER=shop_admin
DB_PASSWORD=shop_pass_2024
```

4. Restart the Flask app (so it picks up `.env`) or run it after the DB is ready.

**Notes**
- If the app cannot connect to Postgres using the values in `.env`, it will fall back to a local SQLite file named `shop_management.db` in the project folder.
- The app creates tables automatically at startup using `db.create_tables()`.

Development / Debugging
- If you see authentication errors from Postgres (e.g., "password authentication failed"), double-check your `.env` and the credentials used by the Postgres container.
- If environment variables seem missing, ensure `.env` is UTF-8 encoded (PowerShell here-strings can produce a different encoding).



