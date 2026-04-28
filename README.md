# To-Do

A minimal Flask + SQLite to-do list webapp with a clean, modern UI.

## Run

```bash
cd todo-app
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

## What's inside

- `app.py` — Flask app with a small REST API (`GET/POST/PATCH/DELETE /api/todos`)
- `templates/index.html` — single-page UI (HTML, CSS, vanilla JS)
- `requirements.txt` — just Flask
- `todos.db` — created automatically on first run

## API

| Method | Path                  | Body                          | Returns       |
|--------|-----------------------|-------------------------------|---------------|
| GET    | `/api/todos`          | —                             | list of todos |
| POST   | `/api/todos`          | `{ "text": "buy milk" }`      | created todo  |
| PATCH  | `/api/todos/<id>`     | `{ "completed": true }` or `{ "text": "…" }` | updated todo  |
| DELETE | `/api/todos/<id>`     | —                             | 204           |
# claudeToDo
