# DataShield AI

A Python tool that masks email addresses and phone numbers in text documents.
## Run (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -v
.venv\Scripts\python -m streamlit run app.py
```

## Limitations

Only common email formats, Indian mobile numbers and US-style phone numbers
are detected. Other 10-digit IDs may be masked by mistake. 
Name masking is experimental: it can miss names and mask ordinary words.
Disguised emails are not masked.
## Local masking API

Run `python -m uvicorn api:app --host 127.0.0.1 --port 8000` with the project environment active.
Open http://127.0.0.1:8000/docs for interactive Swagger examples. Use synthetic data.
This learning API has no authentication. Keep it local and review output before sharing.

- GET /health returns service status.
- POST /mask/text accepts `{"text":"Email alex@example.com","mask_names":false}` (1 to 100,000 characters).
- POST /mask/json accepts `{"data":[{"name":"Alex Smith","email":"alex@example.com"}],"mask_names":true}`.

Both return `masked` and per-category `counts`. Optional name masking defaults to false.
Text uses experimental name recognition. JSON uses recognized name fields and leaves keys unchanged.
Invalid request bodies return HTTP 422 without repeating the input.
