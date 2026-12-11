# FIN 43900 Capstone — Integrated Financial Analysis System

**AI-use statement:** ChatGPT was used to assist with repository assembly, code drafting, and documentation. I am responsible for inspecting, testing, and correcting AI-assisted work. **I own the financial analysis, interpretation, and final decisions. This is an educational project, not investment advice.**

## Decision question
Can an integrated workflow that combines Apple corporate valuation, investment-portfolio analysis, and a rules-based client risk check support a committee decision? The committee must decide the investment action.

## Reuse disclosure
- Project 1: `corporate_finance/model.py` and its forecast/DCF architecture are carried forward.
- Project 2: original app, `portfolio_core.py`, tests and documents are preserved in `portfolio_management/source_project/`. The old app is not silently represented as fully repaired; identified issues are recorded in `docs/validation-and-ai-use.md`.
- Weeks 13–14: student robo-advisor, `robo_advisor/robo_core.py`.
- Capstone integration and AI layer: new work in this repository.

## Setup
Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The robo-advisor downloads monthly data from the Ken French Data Library and FRED. Internet access is required. Historical Treasury-yield-derived bond returns are an approximation, not a published bond index.

## Generative AI
The Week 14 letter generator is in `ai_component/client_letter.py`, function `generate_letter`. Configure `GENAI_API_URL`, `GENAI_API_KEY`, and `GENAI_MODEL` according to the current Purdue GenAI Studio/RCAC API documentation. Never commit credentials. The current endpoint adapter is OpenAI-chat-completions-shaped and must be reconciled with the actual Purdue endpoint schema before use. The numerical audit is a preliminary heuristic, not a proof of factual correctness. If API access is unavailable, follow the documented manual protocol in the validation record: preserve the exact prompt, full output, evidence JSON and human challenge.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Repository map
- `app.py`: integrated Streamlit interface
- `corporate_finance/model.py`: reused Project 1 model
- `portfolio_management/source_project/`: preserved Project 2 files and records
- `robo_advisor/robo_core.py`: Week 13 calculations and data retrieval
- `ai_component/client_letter.py`: Week 14 AI letter and numeric audit
- `tests/`: automated tests
- `docs/`: decision, validation, launch post and video-script templates
