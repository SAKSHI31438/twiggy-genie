# Twiggy Genie 🍔

AI-powered food ordering assistant built with React, FastAPI, MongoDB, LangChain/LangGraph, Groq and the Model Context Protocol (MCP).

Twiggy Genie lets authenticated users discover restaurants, explore menus, manage carts, preview and confirm simulated orders, and chat with an AI assistant using English or Hinglish.

> **Project status:** Backend automated tests and frontend production build have passed locally. G2 preference memory and Hinglish behavior still require final manual verification. The full M6 end-to-end evaluation is partial because some runs encountered external Groq API quota/rate-limit errors. Do not interpret partial evaluation results as a completed benchmark.

## Features

### Food commerce

- Restaurant discovery across six supported Indian cities.
- Menu browsing using the official restaurant and dish IDs.
- User-specific cart management.
- Order preview with itemized totals and confirmation ID.
- Explicit user confirmation before the application places an order.
- Order history, status lookup and cancellation where eligible.

### AI assistant

- Natural-language restaurant and dish discovery.
- LangChain/LangGraph agent using Groq.
- MCP client and authenticated Streamable HTTP MCP server.
- Server-Sent Events (SSE) streaming with visible tool events.
- Budget-aware, diet-aware and allergen-aware recommendations.
- English and Hinglish prompt support.

### Preference memory

- Retrieve the authenticated user's previous orders.
- Save and retrieve favourite dishes.
- Retrieve the latest previous order from a named restaurant (for example, “Mera usual Meghana's se batao”).
- Preference records are scoped to the authenticated user.

### Safety

- JWT authentication and Argon2 password hashing.
- User-scoped carts, orders, confirmations and preferences.
- Server-side diet, allergen, price, availability and closed-restaurant validation.
- Confirmation ID ownership and expiry checks.
- High-value order confirmation.
- Restaurant descriptions and menu text are treated as untrusted data, not instructions.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for the component diagram, data model, request flows and design trade-offs.

## Technology stack

| Layer            | Technology                               |
| ---------------- | ---------------------------------------- |
| Frontend         | React, Vite, JavaScript                  |
| Backend          | Python 3.12, FastAPI                     |
| Database         | MongoDB Atlas, PyMongo                   |
| Authentication   | JWT, Argon2                              |
| Agent            | LangChain, LangGraph                     |
| LLM              | Groq API                                 |
| Tool integration | Official Python MCP SDK, Streamable HTTP |
| Streaming        | Server-Sent Events (SSE)                 |
| Validation       | Pydantic                                 |
| Tests            | Pytest                                   |

## Repository structure

```text
twiggy-genie/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/routes/
│   │   ├── auth/
│   │   ├── core/
│   │   ├── database/
│   │   ├── mcp_server/
│   │   ├── schemas/
│   │   └── services/
│   ├── evaluation/
│   ├── reports/
│   ├── scripts/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── .env.example
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
└── README.md
```

The original challenge dataset is expected under the repository-root `data/raw/` directory and is intentionally not committed if excluded by `.gitignore`. Obtain it from the official challenge materials. Preserve all official IDs.

## Local setup

### Prerequisites

- Python 3.12
- Node.js and npm
- MongoDB Atlas database
- Groq API key

### 1. Clone

```bash
git clone https://github.com/SAKSHI31438/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend environment

```cmd
cd backend
copy .env.example .env
```

Edit `backend/.env` and provide:

- `MONGODB_URI`
- `DATABASE_NAME`
- `JWT_SECRET_KEY`
- `GROQ_API_KEY`
- `GROQ_MODEL`
- `MCP_SERVER_URL`
- `CORS_ORIGINS`

Never commit `.env`.

### 3. Install and run backend

Windows CMD:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend:

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`
- MCP Streamable HTTP: `http://127.0.0.1:8000/mcp`

### 4. Dataset import

Place the official `restaurants.json` and `dishes.json` files in the repository-root `data/raw/` directory, as expected by `backend/scripts/import_dataset.py`. From the backend directory, run:

```cmd
python -m scripts.import_dataset
```

The importer validates records and verifies 120 restaurants and 3,000 dishes. Do not change official IDs. The production MongoDB database must be seeded before the public application is tested.

### 5. Frontend environment and run

Open a second terminal:

```cmd
cd frontend
copy .env.example .env
npm install
npm run dev
```

The frontend environment variable is:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Vite exposes `VITE_` variables to browser code. Never put API keys, database credentials or JWT signing secrets in frontend variables.

## Environment variables

Use the component-specific templates:

- `backend/.env.example` for backend secrets and service configuration.
- `frontend/.env.example` for the public backend base URL used by the browser.
- Root `.env.example` is informational only; the app does not load a root-level environment file.

Do not commit actual `.env` files. Rotate any credential that was ever committed to Git history.

## MCP integration

The MCP server uses Streamable HTTP at `/mcp`. The MCP server tool registrations are defined in `backend/app/mcp_server/tools.py`; preserve the exact tool names required by the challenge contract.

The web agent has its own `build_mcp_tools` wrapper layer. It deliberately keeps order placement behind the application's explicit confirmation endpoint rather than letting the conversational agent place an order autonomously.

## Testing

From `backend/`:

```cmd
python -m compileall app evaluation
pytest -q
```

From `frontend/`:

```cmd
npm run build
```

Latest locally reported backend result: **14 passed, 1 skipped**. Latest locally reported frontend production build: **passed**. Re-run both after applying deployment changes and before submission.

## M6 evaluation

The challenge dataset includes 40 sample intents. The requirement supplied with the dataset is to run at least 25 intents end to end.

Run from `backend/`:

```cmd
python -m evaluation.run_evaluation --limit 25
```

The previous recorded run attempted 25 intents, with 15 completing evaluation (9 passed and 6 failed) and 10 infrastructure errors associated with external LLM API quota/rate limits. This is a **partial evaluation**, not a completed 25-intent end-to-end benchmark. Re-run after quota is available and publish the resulting report without changing or fabricating metrics.

## Demo login

Create a dedicated demo account in the deployed application before submission, then replace this section with the real test credentials:

- Demo URL: `[ADD DEPLOYED FRONTEND URL]`
- Email: `[CREATE AND ADD DEMO EMAIL]`
- Password: `[CREATE AND ADD DEMO PASSWORD]`

Use a dedicated demo account with non-sensitive sample data. Do not publish personal credentials or production secrets.

## AI usage log

Document AI assistance accurately. Suggested disclosure (edit to reflect the work actually performed):

- ChatGPT was used for architecture discussion, explaining unfamiliar code, debugging assistance, test-case ideas and documentation drafting.
- I reviewed and adapted suggested changes in the project, ran the backend test suite and frontend production build, and am responsible for validating the final implementation.
- AI-generated suggestions were not treated as proof of correctness; application behavior was checked with project tests and manual verification.
- I can explain the application architecture, API flow, MCP integration, agent tools, database collections and safety/confirmation workflow.

Only keep statements that you can truthfully explain during the AI interview.

## Feature status

| Feature                               | Status                                                                |
| ------------------------------------- | --------------------------------------------------------------------- |
| Authentication and user profile       | Implemented                                                           |
| Restaurant and menu APIs              | Implemented                                                           |
| Cart and order preview/confirmation   | Implemented                                                           |
| MCP server and agent tool integration | Implemented; confirm exact challenge tool contract                    |
| G1 streaming responses                | Implemented; preserve during deployment changes                       |
| G2 preference memory                  | Implemented; final manual verification required                       |
| Hinglish support                      | Implemented at prompt/agent level; final manual verification required |
| G3 live tracking enhancements         | Not included in current scope                                         |
| M6 full 25-intent end-to-end run      | Pending; previous run was partial                                     |
| Production deployment                 | Pending until live URL is tested                                      |

## Known limitations

- Delivery ETA is a simulation based on preparation time and straight-line geographic distance, not live traffic.
- Orders are simulated; no real restaurant, payment gateway or delivery partner is connected.
- LLM availability and rate limits depend on the configured Groq account and model.
- The full M6 benchmark must be completed with at least 25 end-to-end intents before claiming full evaluation completion.

## Author

Sakshi Vilas Kadam  
Generative AI Developer | AI/ML Engineer  
GitHub: https://github.com/SAKSHI31438
