# Prediction Bot API

FastAPI server with **LangChain** and **Groq** to evaluate bets between two competitors **A** and **B**. Submit a bet (amount + description); the API uses Groq to determine which competitor the bet favors.

## Setup

1. **Clone / enter project and create a virtualenv**

   ```bash
   cd prediction_bot
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Groq**

   - Get an API key from [Groq Console](https://console.groq.com/).
   - Copy `.env.example` to `.env` and set your key:

   ```bash
   cp .env.example .env
   # Edit .env and set:
   # GROQ_API_KEY=your_groq_api_key_here
   ```

## Run the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000  
- Interactive docs: http://localhost:8000/docs  

## API overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Info and links |
| `/health` | GET | Health check; shows if Groq is configured |
| `/competitors` | GET | List competitors A and B |
| `/evaluate` | POST | Submit a bet; returns which competitor (A or B) the bet favors (via Groq) |

### Evaluate a bet (POST `/evaluate`)

Request body:

```json
{
  "competitor_a": "Yes",
  "competitor_b": "No",
  "description": "iran will attack us first"
}
```

- **competitor_a**: `"Yes"` or `"No"`  
- **competitor_b**: `"Yes"` or `"No"`  
- **description**: context or scenario (e.g. "iran will attack us first")

Response (example):

```json
{
  "favored_competitor": "A",
  "confidence": "high",
  "reasoning": "Team A has strong recent form and favorable odds; the bet favors A."
}
```

Groq (via LangChain) uses the description to decide whether the bet favors **A** or **B** and returns confidence and reasoning.

## Project layout

```
prediction_bot/
├── app/
│   ├── __init__.py
│   ├── config.py       # Settings (Groq model, API key from .env)
│   ├── models.py      # Pydantic models (BetRequest, BetFavorResponse, Competitor)
│   ├── groq_service.py # LangChain + Groq evaluation
│   └── main.py        # FastAPI app and routes
├── requirements.txt
├── .env.example
└── README.md
```

## Optional env vars

In `.env` you can optionally set:

- `GROQ_MODEL` – Groq model name (default: `llama-3.1-8b-instant`)
- `GROQ_TEMPERATURE` – 0.0–1.0 (default: `0.2`)
- `GROQ_MAX_TOKENS` – max response tokens (default: `512`)
