# Twiggy Genie 🍔

**An AI-powered food ordering assistant that lets users discover restaurants, explore menus, manage carts, and track orders through natural language conversations and MCP tools.**

Twiggy Genie combines an AI agent, a food commerce backend, and the Model Context Protocol (MCP) to create an intelligent food-ordering experience.

## ✨ Features

### AI-Powered Food Assistant

- Natural language food search and recommendations.
- Restaurant and menu discovery based on user preferences.
- Context-aware conversations using LangChain and LangGraph.
- Tool calling through an MCP server.
- Streaming responses with Server-Sent Events (SSE).

### Personalized Food Recommendations

- Dietary preferences: Vegetarian, Non-Vegetarian, Jain, and Eggetarian.
- Allergen-aware food filtering.
- City-based restaurant discovery.
- Budget-aware recommendations.
- Delivery ETA estimation.

### Food Ordering and Cart Management

- Add dishes to cart.
- Update item quantities.
- Remove individual items or clear the cart.
- Calculate subtotal, delivery fee, taxes, and total.
- Generate order previews and confirmation IDs.
- Explicit confirmation before placing orders.
- Order history, tracking, and cancellation.

### Authentication and User Profiles

- User registration and login.
- JWT-based authentication.
- Password hashing using Argon2.
- User-specific carts and orders.
- Manage profile, addresses, dietary preferences, allergens, and budget.

### MCP Integration

- MCP server using the official Python SDK.
- Streamable HTTP transport.
- Authenticated MCP endpoint.
- AI agent accesses backend capabilities through MCP tools.

### Safety and Validation

- Dietary and allergen validation.
- Server-side cart and order validation.
- Budget checks before order confirmation.
- Confirmation ID validation and expiration.
- Additional confirmation for high-value orders.
- Protection against unauthorized access and prompt injection attempts.

## 🏗️ Architecture

```text
                 React Frontend
                       |
                       v
                FastAPI Backend
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Auth API    Commerce API   AI Agent
          |            |            |
          |            |            v
          |            |       LangChain /
          |            |       LangGraph
          |            |            |
          |            |            v
          |            |        MCP Client
          |            |            |
          +------------+------------+
                       |
                       v
                  MCP Server
                       |
                       v
                  MongoDB Atlas
```

The React application communicates with the FastAPI backend. The AI agent uses an MCP client to access food-commerce capabilities exposed by the MCP server. MongoDB stores users, restaurants, dishes, carts, and orders.

## 🛠️ Tech Stack

| Layer          | Technologies                    |
| -------------- | ------------------------------- |
| Frontend       | React, Vite, JavaScript         |
| Styling        | CSS                             |
| Backend        | Python, FastAPI                 |
| Database       | MongoDB Atlas, PyMongo          |
| Authentication | JWT, Argon2                     |
| AI Framework   | LangChain, LangGraph            |
| LLM            | Groq API                        |
| MCP            | Official Python MCP SDK         |
| Communication  | REST APIs, Streamable HTTP, SSE |
| Validation     | Pydantic                        |
| Testing        | Pytest                          |

## 📂 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── genie_agent.py
│   │   │   └── mcp_client.py
│   │   │
│   │   ├── api/
│   │   │   └── routes/
│   │   │
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── mcp_server/
│   │   └── main.py
│   │
│   ├── evaluation/
│   │   ├── run_evaluation.py
│   │   ├── metrics.py
│   │   └── report.py
│   │
│   ├── tests/
│   ├── reports/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── .env.example
│
├── data/
│   └── raw/
│
├── .gitignore
└── README.md
```

## ⚙️ Prerequisites

Install the following before running the application:

- Python 3.12
- Node.js and npm
- MongoDB Atlas account
- Groq API key
- Git

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd twiggy-genie
```

### 2. Backend setup

```bash
cd backend

python -m venv venv
```

Activate the virtual environment:

**Windows:**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file inside the `backend` directory using `.env.example` as a reference.

Configure:

```env
MONGODB_URI=your_mongodb_connection_string
DATABASE_NAME=twiggy_genie

JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

MCP_SERVER_URL=http://127.0.0.1:8000/mcp
```

Use your actual credentials locally. Never commit `.env` or expose API keys.

### 4. Start the backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Open the local URL displayed by Vite.

## 🔌 MCP Integration

Twiggy Genie uses the Model Context Protocol to connect the AI agent with backend food-ordering capabilities.

**MCP endpoint:**

```text
http://127.0.0.1:8000/mcp
```

**Transport:** Streamable HTTP

The MCP server exposes food-commerce operations to the AI agent. The agent can discover restaurants, search menus, manage cart operations, calculate order totals, and retrieve order information through available tools.

Order placement is handled through a separate explicit confirmation flow rather than allowing the AI agent to place orders autonomously.

## 📊 Evaluation and Reporting

An automated evaluation framework is included to assess the AI agent using predefined food-ordering scenarios.

It covers:

- Dietary preference and allergen compliance.
- Budget constraints.
- Order confirmation behavior.
- Prompt injection handling.
- Tool-call count.
- Response latency.
- Automated JSON and Markdown reporting.

Run the evaluation from the backend directory:

```bash
python -m evaluation.run_evaluation --limit 1
```

To run a larger evaluation:

```bash
python -m evaluation.run_evaluation --limit 25
```

Generated reports:

```text
backend/reports/
├── evaluation_results.json
└── evaluation_report.md
```

**Evaluation note:** The evaluation framework is implemented and partially tested. Full end-to-end benchmarking remains pending due to external LLM API rate limits. Infrastructure errors are tracked separately from agent task failures. API cost estimates are not reported without actual usage-cost data.

## 🧪 Testing

Run backend tests from the backend directory:

```bash
pytest -q
```

Run Python compilation checks:

```bash
python -m compileall app evaluation
```

Build the frontend:

```bash
cd frontend
npm run build
```

## 🔐 Security Considerations

- JWT-based authentication.
- Password hashing.
- User-specific resource access.
- Server-side dietary and allergen validation.
- Server-side price and availability validation.
- Confirmation ID expiration and ownership checks.
- Explicit confirmation before order placement.
- Environment-based secrets management.

## 🎯 Project Goals

Twiggy Genie demonstrates how conversational AI, tool calling, MCP, backend APIs, and database systems can work together to build a practical agentic AI application.

The project focuses on moving beyond simple chatbot responses toward an AI agent that can interact with real application capabilities while respecting user preferences, safety constraints, and explicit authorization.

## 👩‍💻 Author

**Sakshi Vilas Kadam**

Generative AI Developer | AI/ML Engineer

- GitHub: https://github.com/SAKSHI31438

---

_Built as an AI-powered food-ordering application using MCP and Agentic AI._
