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