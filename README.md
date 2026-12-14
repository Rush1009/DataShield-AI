# DataShield AI

A Python tool that finds and masks email addresses in text documents.

## Run (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -v
.venv\Scripts\python -m streamlit run app.py
```

## Limitations

Only common email formats are detected. Names, phone numbers and
disguised emails are not masked.
git add README.md app.py requirements.txt
git commit -m "Add Streamlit email masking app"
git status