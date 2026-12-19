# SchemeSaathi 🇮🇳

Multilingual (Hindi / Hinglish / English) GenAI assistant that helps citizens discover government schemes
and check whether they are eligible.

## Features
- **AI chat agent** (Claude + tool use): asks follow-up questions, searches schemes, checks eligibility
- **RAG search** with multilingual sentence embeddings (keyword fallback if the model is unavailable)
- **Deterministic rule engine**: eligibility is decided by code, so the LLM cannot invent rules
- **Eligibility form** that works without any API key
- Official links and document checklist for every scheme
- Evaluation script and unit tests

## Architecture
```
User -> Streamlit UI -> Agent (Claude)
                         |-- search_schemes   -> Retriever (embeddings over data/schemes.json)
                         |-- check_eligibility -> Rule engine (data/rules.json)
```

## Run locally
```
pip install -r requirements.txt
copy .env.example .env     # add your ANTHROPIC_API_KEY
streamlit run app.py
```
Evaluate / test: `python evaluate.py` and `pytest`

## Docker
```
docker build -t schemesaathi .
docker run -p 8501:8501 --env-file .env schemesaathi
```

## Results
Retrieval top-1 accuracy: _run `python evaluate.py` and fill in_

## Adding schemes
Add an entry in `data/schemes.json` (name, tags, eligibility, benefits, documents, official_link)
and its rules in `data/rules.json`. Verify every detail on the official portal first.

## Disclaimer
Scheme data is a sample and can become outdated. Always confirm eligibility on the official website.
