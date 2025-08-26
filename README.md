# Name → Gender Classifier (Streamlit)

Upload a CSV/Excel, choose the first-name column, and download a file with a new `gender_mf` column (**m / f / unknown**).

## Local run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repo (e.g. `name-gender-classifier`).
2. Go to https://share.streamlit.io → **New app** → pick your repo.
3. Set **Main file path** to `app.py` and **Branch** to `main` (or the one you use).
4. **Deploy**.

### Notes
- Python version is pinned via `runtime.txt`.
- No secrets required.
- Optional manual overrides: edit `overrides.csv` (name,gender_mf).

