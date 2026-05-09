# PELS — Prompt Engineering Literacy Scale

A clean, modern web app that evaluates prompt quality across 6 dimensions, generates an overall score, provides feedback, and rewrites the prompt — all **without requiring an API key**.

---

## Features

- **Instant local evaluation** — works 100% offline via a rule-based NLP engine
- **API mode** — plug in an OpenAI or Groq key for LLM-powered evaluation
- **6 evaluation dimensions**: Clarity, Specificity, Context Depth, Task Definition, Constraints Quality, Structure
- **Improved prompt** generated automatically
- **Animated dark UI** — premium, internship-showcase quality

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 2. Run

```bash
python -m uvicorn backend.main:app --reload
```

Then open: [http://localhost:8000](http://localhost:8000)

---

## Fallback Mode (No API Key Required)

By default, `USE_API=false` in `.env`. The app uses a local rule-based engine to:
- Score all 6 dimensions
- Compute a weighted final score
- Generate written feedback
- Produce an improved version of the prompt

This mode **never crashes, never calls external services, always works**.

---

## API Mode (Optional)

Edit `.env`:

```env
# Option A — Groq (free, fast)
GROQ_API_KEY=your_key_here
USE_API=true

# Option B — OpenAI
OPENAI_API_KEY=your_key_here
MODEL_NAME=gpt-4o-mini
USE_API=true
```

Restart the server. The header pill will show `● API` when active.

---

## Evaluation Dimensions

| Dimension            | Weight | What it measures                              |
|----------------------|--------|-----------------------------------------------|
| Clarity              | 20%    | Clear, unambiguous language                   |
| Specificity          | 20%    | Precise instructions and formatting signals   |
| Task Definition      | 20%    | Action verbs and expected output              |
| Context Depth        | 15%    | Background, persona, audience framing         |
| Constraints Quality  | 15%    | Boundaries, tone, length rules                |
| Structure            | 10%    | Use of sections, lists, and labels            |

---

## Project Structure

```
pels/
├── backend/
│   ├── main.py          # FastAPI app + routes
│   ├── config.py        # Env config loader
│   ├── evaluator.py     # Mode dispatcher
│   ├── fallback_engine.py  # Rule-based scorer
│   ├── llm_client.py    # API mode client
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── .env
├── run.sh / run.bat
└── README.md
```

---

## Scripts

| Script      | Purpose                          |
|-------------|----------------------------------|
| `setup.sh`  | Install dependencies (Linux/Mac) |
| `setup.bat` | Install dependencies (Windows)   |
| `run.sh`    | Start server (Linux/Mac)         |
| `run.bat`   | Start server (Windows)           |

---

## API Endpoints

| Method | Path            | Description              |
|--------|-----------------|--------------------------|
| GET    | `/`             | Serve frontend           |
| GET    | `/api/health`   | Health check + mode      |
| POST   | `/api/evaluate` | Evaluate a prompt        |

### POST `/api/evaluate`

**Request:**
```json
{ "prompt": "Your prompt here" }
```

**Response:**
```json
{
  "mode": "FALLBACK",
  "scores": {
    "clarity": 7.5,
    "specificity": 6.0,
    "context_depth": 5.5,
    "task_definition": 8.0,
    "constraints_quality": 4.5,
    "structure": 7.0
  },
  "final_score": 6.75,
  "feedback": "...",
  "improved_prompt": "...",
  "reasoning": { ... }
}
```
