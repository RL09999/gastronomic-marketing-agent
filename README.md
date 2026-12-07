# Gastronomic Marketing Agent — starter (v0.1)

Local single-brand prototype, then private Cloud Run pilot. No managed LangChain service required. Only smoke and offline core tests are included. Real API integration must be verified with your key. No automatic posting, internet research, Drive integration, image ingestion or durable cloud database yet. User must export the review record before session ends.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
open -e .env
python -m pytest -q
python smoke.py
python -m streamlit run app.py
```
Set your own OpenAI key and available model in `.env`. Never commit it. Use the accompanying Chinese manual for exact steps. Do not expose the app publicly. `builder/` contains the original Builder Skill plus the scoped Claude Code instructions in `CLAUDE.md`.
