# User CRUD app

A single-page user manager built with HTML, CSS, JavaScript, FastAPI, and MySQL. The browser page lists, adds, edits, and deletes users without navigating away.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.0 or newer
- A terminal and a web browser

If Python is not installed, open a **PowerShell** terminal (not Git Bash) and install Python 3.12:

```powershell
winget install --exact --id Python.Python.3.12
```

Alternatively, install Python 3.10 or newer from <https://www.python.org/downloads/windows/> and enable **Add python.exe to PATH** in the installer. Restart VS Code after installation, then verify `python --version` in Git Bash before continuing.

## 1. Create the database

Sign in to MySQL and run the SQL in [`schema.sql`](./schema.sql). It creates the `python-task` database and its `users` table. The table has the requested `firstname`, `lastname`, `emailId`, and `password` columns, plus an `id` primary key for CRUD operations. Email addresses must be unique.

The `password` column stores a PBKDF2 hash, never the original password.

## 2. Configure the app

Open Git Bash in this project folder and run:

```bash
python -m venv .venv
source .venv/Scripts/activate
he API is unavailable from a local file. Start FastAPI and open http://127.0.0.1:8000/.he API is unavailable from a local file. Start FastAPI and open http://127.0.0.1:8000/.
```

In PowerShell, use:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In Command Prompt, activate it with:

```bat
.venv\Scripts\activate.bat
```

Copy `.env.example` to `.env` and set the MySQL username and password for your local server. In PowerShell:

```powershell
Copy-Item .env.example .env
```

In Git Bash, use `cp .env.example .env` only if `.env` does not already exist. Do not overwrite an existing `.env` containing your database settings.

Keep `.env` private; it is ignored by Git.

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_NAME=python-task
DB_USER=root
DB_PASSWORD=your_mysql_password
```

## 3. Run the app

With the virtual environment active:

```powershell
python -m uvicorn main:app --reload
```

Use the same `python -m uvicorn main:app --reload` command in Git Bash.

Open <http://127.0.0.1:8000/>. All CRUD actions are available from this page. Do not double-click `static/index.html`: opening it as a local file only previews the page and cannot connect to the API. The API uses consistent paths without trailing slashes:

| Method | Path | Action |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `POST` | `/api/users` | Add a user |
| `PATCH` | `/api/users/{id}` | Edit a user; omit `password` to keep the current password |
| `DELETE` | `/api/users/{id}` | Delete a user |

FastAPI's interactive API documentation is at <http://127.0.0.1:8000/docs>.

## Troubleshooting

- **MySQL connection error:** Confirm MySQL is running and `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_PASSWORD` in `.env` match your MySQL setup.
- **Unknown database or table:** Run [`schema.sql`](./schema.sql) in MySQL before starting the app.
- **Address already in use:** Stop the other process using port `8000`, or run `python -m uvicorn main:app --reload --port 8001` and open <http://127.0.0.1:8001/>.
- **PowerShell blocks activation:** Use Command Prompt activation shown above, or run the virtual environment's Python directly: `.venv\Scripts\python.exe -m pip install -r requirements.txt` then `.venv\Scripts\python.exe -m uvicorn main:app --reload`.
- **`uvicorn` is not recognized:** Install dependencies in the virtual environment, then launch it with `python -m uvicorn main:app --reload` instead of calling `uvicorn` directly.

## Database queries

The SQL is kept short and parameterized in `main.py` so user input is not inserted into a query string. To inspect records directly in MySQL:

```sql
USE `python-task`;
SELECT id, firstname, lastname, emailId FROM users;
```

Passwords are intentionally excluded from the list query and API responses.
