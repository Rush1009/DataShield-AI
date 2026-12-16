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

## Mask a file locally

In Swagger UI, expand POST /mask/file, select Try it out, choose a synthetic
file and set mask_names if needed. The response downloads as masked.txt,
masked.csv, masked.xlsx or masked.json. X-Masked-Count reports replacements.

    curl.exe -f -F "file=@customer_test.csv" -F "mask_names=true" http://127.0.0.1:8000/mask/file -o masked.csv

TXT, CSV and JSON use UTF-8. PDF returns extracted text only, with no OCR or
redaction of the source document. XLSX exports data only and may lose formulas,
charts and formatting. Review headers, worksheet names and JSON keys before sharing.
Name masking defaults to off and uses recognized fields for structured files.

Use small, trusted samples locally. The handler checks the 5 MiB file limit
after multipart parsing. XLSX entries are limited to 25 MiB in total declared
expanded size. These checks do not bound overall request or parser memory.
Errors include 413 for oversized files, 415 for unsupported extensions and
422 for invalid forms or unreadable input.
