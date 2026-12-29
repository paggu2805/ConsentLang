# Quickstart

## Install

```powershell
cd consentlang
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Verify the interpreter

```powershell
python -m pytest -v
python cli.py examples
```

## Run your first policy

Save as `first.consent`:

```text
POLICY "My First Policy"
DEFAULT DENY

DATA email CLASSIFICATION PERSONAL
PURPOSE analytics

GRANT email FOR analytics
ON "2026-01-10"
EXPIRES "2027-01-10"

REQUEST email FOR analytics
AT "2026-06-15"

CHECK ALL
```

```powershell
python cli.py run first.consent
python cli.py check first.consent
python cli.py explain first.consent --request 1
python cli.py run first.consent --json
python cli.py run first.consent --audit audit.json
```

## Launch the Studio

```powershell
py -3.11 -m streamlit run app.py
```

Start with the **Guided demo** tab to click through six one-step scenarios (default deny, grant, expiration, withdrawal, conflict, full campus policy). Then use **Playground** to edit and run programs, **Simulator** to test arbitrary requests, **Policy matrix** to view decisions by date, **Explanations** for reasoning, **Audit history** for CSV/JSON export, and **Docs** for the keyword reference.
