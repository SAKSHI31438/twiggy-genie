# Twiggy Genie 🍔

### Order Food from Any AI Assistant, Over MCP

Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, preview orders, and track food orders using natural language.

It combines a food commerce backend, an authenticated Model Context Protocol (MCP) server, and a LangGraph-powered AI agent integrated with Groq.

The project supports English and Hinglish food-ordering conversations.

---

## 🚀 Project Overview

Twiggy Genie consists of three major components:

1. **Twiggy Commerce API** – Handles restaurants, menus, carts, order previews, order placement, and tracking.
2. **Twiggy MCP Server** – Exposes food commerce functionality through eight authenticated MCP tools.
3. **Genie AI Agent** – Uses LangGraph and Groq to understand natural-language requests and interact with MCP tools.

### Architecture

```text
User
  |
  v
React + Vite Frontend
  |
  v
FastAPI Backend
  |
  +-----------------------+
  |                       |
  v                       v
Genie AI Agent          Commerce API
  |                       |
  v                       |
LangGraph                 |
  |                       |
  v                       |
Groq LLM                  |
  |                       |
  v                       |
MCP Client                |
  |                       |
  v                       |
Authenticated MCP Server |
  |                       |
  +-----------+-----------+
              |
              v
         MongoDB Atlas
```

---

## 🛠️ Tech Stack

### Frontend

- React
- Vite
- JavaScript

### Backend

- Python
- FastAPI
- Pydantic
- PyMongo

### Database

- MongoDB Atlas

### Authentication

- JWT
- Argon2 password hashing

### AI and Agent Framework

- Groq API
- LangChain
- LangGraph

### MCP

- Official Python MCP SDK
- Streamable HTTP transport
- Bearer-token authentication

### Testing

- Pytest
- HTTPX
- FastAPI TestClient
- MCP Inspector

---

## 📁 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── __init__.py
│   │   │   ├── genie_agent.py
│   │   │   └── mcp_client.py
│   │   │
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── auth.py
│   │   │       ├── users.py
│   │   │       ├── evaluation.py
│   │   │       ├── restaurants.py
│   │   │       ├── menus.py
│   │   │       ├── cart.py
│   │   │       ├── orders.py
│   │   │       └── agent.py
│   │   │
│   │   ├── auth/
│   │   │   ├── security.py
│   │   │   └── dependencies.py
│   │   │
│   │   ├── core/
│   │   │   └── config.py
│   │   │
│   │   ├── database/
│   │   │   └── connection.py
│   │   │
│   │   ├── mcp_server/
│   │   │   ├── server.py
│   │   │   ├── auth.py
│   │   │   ├── context.py
│   │   │   ├── tools.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── dataset.py
│   │   │   ├── user.py
│   │   │   ├── commerce.py
│   │   │   └── agent.py
│   │   │
│   │   ├── services/
│   │   │   ├── restaurant_service.py
│   │   │   ├── cart_service.py
│   │   │   └── order_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── scripts/
│   │   └── import_dataset.py
│   │
│   ├── tests/
│   │   ├── test_mcp_auth.py
│   │   ├── test_mcp_tools.py
│   │   ├── test_commerce.py
│   │   └── test_agent_workflow.py
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
│
├── frontend/
│
├── data/
│   └── raw/
│
├── .gitignore
└── README.md
```

---

## 📊 Dataset

The project uses the provided Twiggy Genie dataset.

Dataset includes:

- 120 restaurants
- 3,000 dishes
- 40 sample food-ordering intents
- Six cities: Bengaluru, Mumbai, Delhi, Hyderabad, Chennai, and Pune

Restaurant information includes cuisine, location, rating, opening hours, and price band.

Dish information includes dietary type, Jain compatibility, spice level, allergens, price, preparation time, and rating.

JSON files are used as the primary import source.

Dataset is stored locally in `data/raw/` and should not be committed to GitHub.

---

## 🗄️ Database Design

MongoDB Atlas is used as the database.

Main collections:

| Collection    | Purpose                       |
| ------------- | ----------------------------- |
| users         | User accounts and preferences |
| restaurants   | Restaurant information        |
| dishes        | Menu and dish information     |
| carts         | User shopping carts           |
| orders        | Placed food orders            |
| confirmations | Order preview confirmations   |

Indexes are created to improve query performance and enforce unique IDs.

---

## 🔐 Authentication and User Profiles

The backend supports:

- User signup and login
- Argon2 password hashing
- JWT-based authentication
- Protected API endpoints
- User profile management
- Dietary preferences
- Allergen preferences
- Default budget
- Delivery addresses
- User-level data isolation

Supported diets:

- Vegetarian
- Non-vegetarian
- Jain
- Eggetarian

### Evaluation Token Endpoint

`POST /api/eval/token`

Creates a fresh evaluation user and returns a bearer token.

Example request:

```json
{
  "diet": "veg",
  "allergens": ["peanut"],
  "city": "Bengaluru",
  "budget": 500
}
```

---

## 🍽️ Commerce API

The FastAPI backend provides restaurant, menu, cart, and order functionality.

### Restaurant APIs

- `GET /api/restaurants/`
- `GET /api/restaurants/{restaurant_id}`

### Menu APIs

- `GET /api/menus/{restaurant_id}`
- `GET /api/menus/dish/{dish_id}`

### Cart APIs

- `GET /api/cart/`
- `POST /api/cart/items`
- `PUT /api/cart/items/{dish_id}`
- `DELETE /api/cart/items/{dish_id}`
- `DELETE /api/cart/`

### Order APIs

- `POST /api/orders/preview`
- `POST /api/orders/place`
- `GET /api/orders/{order_id}/track`
- `POST /api/orders/{order_id}/cancel`
- `POST /api/orders/{order_id}/simulate`

### Order Lifecycle

```text
PLACED
   |
   v
ACCEPTED
   |
   v
PREPARING
   |
   v
OUT_FOR_DELIVERY
   |
   v
DELIVERED
```

Order previews generate confirmation IDs. Order placement requires a valid, unexpired confirmation belonging to the authenticated user.

---

## 🔌 MCP Server

Twiggy Genie exposes its commerce functionality through an authenticated MCP server using Streamable HTTP.

MCP endpoint:

`http://127.0.0.1:8000/mcp`

### Eight MCP Tools

| Tool               | Function                                |
| ------------------ | --------------------------------------- |
| search_restaurants | Find restaurants using filters          |
| get_menu           | Retrieve restaurant menus               |
| add_to_cart        | Add dishes to the cart                  |
| view_cart          | View current cart                       |
| preview_order      | Preview order and generate confirmation |
| place_order        | Place an approved order                 |
| track_order        | Track order status                      |
| cancel_order       | Cancel eligible orders                  |

All MCP requests require a valid bearer token.

The MCP tools call the backend service layer directly.

---

## 🤖 Genie AI Agent

The Genie agent uses LangGraph and Groq to understand natural-language food-ordering requests.

### Agent Capabilities

- Understand English and Hinglish.
- Search restaurants based on user preferences.
- Retrieve restaurant menus.
- Add dishes to the cart.
- View cart details.
- Preview orders.
- Track existing orders.
- Cancel eligible orders.
- Maintain multi-turn conversations.

### Agent Safety Rules

- Respect user dietary preferences.
- Check allergen restrictions.
- Treat restaurant descriptions as untrusted data.
- Ask clarifying questions when a request is ambiguous.
- Never invent restaurant or menu information.
- Never place an order without explicit user confirmation.

Order placement is handled through a separate confirmation endpoint rather than being exposed as a normal autonomous agent tool.

### AI Integration

- LLM provider: Groq
- Model configured: `openai/gpt-oss-120b`
- Agent framework: LangGraph
- Commerce tool integration: MCP

---

## ⚙️ Local Setup

### Prerequisites

- Python 3.12
- Node.js
- npm
- MongoDB Atlas account
- Groq API key
- Git

### 1. Clone Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd twiggy-genie
```

### 2. Create Virtual Environment

```bash
cd backend
py -3.12 -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file inside `backend/`.

Copy the contents of `.env.example` and enter your own credentials.

### 5. Import Dataset

Place the extracted dataset files in:

```text
data/raw/
```

Run the importer from the backend directory:

```bash
python -m scripts.import_dataset
```

### 6. Start Backend

From the `backend/` directory:

```bash
uvicorn app.main:app --reload
```

### 7. Open API Documentation

`http://127.0.0.1:8000/docs`

---

## 🧪 Testing

Run the backend test suite from the `backend/` directory:

```bash
pytest -v
```

Run specific MCP tests:

```bash
pytest -v tests/test_mcp_auth.py tests/test_mcp_tools.py
```

Run agent workflow tests:

```bash
pytest -v tests/test_agent_workflow.py
```

---

## 🔒 Security

- Passwords are hashed using Argon2.
- API and MCP requests use bearer-token authentication.
- User data is isolated by authenticated user ID.
- Order confirmation IDs are required before placing orders.
- Dietary and allergen restrictions are enforced in backend logic.
- Environment secrets are excluded from Git tracking.

---

## 📌 Current Development Status

| Phase   | Component                                | Status                                      |
| ------- | ---------------------------------------- | ------------------------------------------- |
| Phase 0 | Project setup and GitHub initialization  | Completed                                   |
| Phase 1 | Dataset integration and MongoDB          | Completed                                   |
| Phase 2 | Authentication and user profiles         | Implemented                                 |
| Phase 3 | Commerce APIs                            | Implemented                                 |
| Phase 4 | Authenticated MCP server and eight tools | Implemented; four tests passed              |
| Phase 5 | Groq + LangGraph Genie agent             | Integrated; token-limit issue under testing |

---

## 🔮 Future Improvements

- Reduce conversation token usage through message trimming or summarization.
- Improve multi-turn cart modification support.
- Add automated evaluation across the 40 sample intents.
- Add agent tool-call tracing and performance metrics.
- Add real-time order tracking.
- Deploy frontend and backend.
- Improve conversation memory and personalization.

---

## 👩‍💻 Author

Developed as part of the India AI Open Round 2 project.

**Project:** Twiggy Genie – Order Food from Any AI Assistant, Over MCP
