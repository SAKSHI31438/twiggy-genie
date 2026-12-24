# Twiggy Genie — Architecture

## 1. System overview

Twiggy Genie is a React web application backed by FastAPI. The backend provides authentication, commerce APIs, the AI agent and an authenticated MCP server. MongoDB stores users, catalog data, carts, orders, confirmations and preference memory.

```mermaid
flowchart TD
    U[User / Browser] --> FE[React + Vite Frontend]
    FE -->|REST + JWT| API[FastAPI Backend]
    FE -->|SSE chat stream| AGENT[Genie Agent]
    API --> AUTH[Authentication APIs]
    API --> COM[Commerce APIs]
    API --> AGENT
    AGENT --> LLM[Groq LLM]
    AGENT --> MCPC[MCP Client]
    MCPC -->|Streamable HTTP + bearer token| MCP[MCP Server]
    MCP --> TOOLS[Restaurant / Menu / Cart / Order Tools]
    AUTH --> DB[(MongoDB Atlas)]
    COM --> DB
    TOOLS --> DB
    AGENT --> PREF[Preference Memory Service]
    PREF --> DB
```

## 2. Main components

### Frontend

- React and Vite.
- Authentication context stores the session token in browser local storage.
- API client attaches the bearer token to authenticated REST requests.
- Chat client consumes Server-Sent Events and renders token/tool/cart/completion events.
- Pages/components cover login, signup, chat, restaurant browsing, cart, orders, tracking and profile.

### FastAPI backend

- Authentication routes: signup and login.
- User routes: profile and address/preference management.
- Commerce routes: restaurants, menus, cart and orders.
- Agent routes: non-streaming chat, streaming chat and explicit order confirmation.
- Health endpoint: `/health`.
- MCP endpoint: `/mcp`.

### Genie agent

- LangChain/LangGraph agent using the configured Groq model.
- Builds authenticated tools for each request using the user's access token and profile.
- Uses a conversation/thread identifier for conversation continuity.
- Streams assistant tokens and tool events to the frontend.
- Does not autonomously call order placement from the agent tool set; the application confirmation route handles explicit approval.

### MCP server

- Official Python MCP SDK.
- Streamable HTTP transport.
- Bearer-token authentication binds tool calls to the authenticated user.
- Tool registrations are defined in `backend/app/mcp_server/tools.py`.
- Preserve the exact challenge-required MCP tool names.

### MongoDB

- Catalog and user data are stored in MongoDB collections.
- Indexes are created for common lookup and user-isolation paths.

## 3. Data model

The following describes the principal document shapes visible in the application services. Optional fields may be present depending on the operation.

### `users`

- `id` — application user ID.
- `name`, `email`, `password_hash`.
- `diet`, `allergens`, `city`, `budget`.
- `addresses` — user's saved delivery addresses.

Unique indexes: `email`, `id`.

### `restaurants`

- Official `id` (for example `R001`).
- `name`, `city`, `cuisine`, `description`.
- `lat`, `lng`, `rating`, `open_hours`, `is_open`, `price_band`.

Indexes include `id`, `city`, `cuisine`, `is_open`, and `(city, is_open)`.

### `dishes`

- Official `id` (for example `D0001`).
- `restaurant_id`, `name`, `veg_type`, `jain_friendly`.
- `spice_level`, `allergens`, `price`, `prep_minutes`, `rating`.
- Optional availability fields may be present.

Indexes include `id`, `restaurant_id`, `veg_type`, `jain_friendly`, `allergens`, and `(restaurant_id, veg_type, price)`.

### `carts`

- `user_id`.
- `items`: dish ID, restaurant ID, name, quantity and current price.
- Cart totals are calculated by the cart service.

Unique index: `user_id`.

### `orders`

- `order_id`, `user_id`, `restaurant_id`, `restaurant_name`.
- `items`, `subtotal`, `delivery_fee`, `tax`, `total`.
- `distance_km`, `eta_minutes`, `status`, `status_history`.
- `created_at`, `updated_at`, `cancel_reason`.

Indexes: unique `order_id` and `user_id`.

### `confirmations`

- `confirmation_id`, `user_id`, `restaurant_id`.
- Previewed items and totals.
- Delivery coordinates, distance and ETA.
- `expires_at`, `created_at`, `used`.

Indexes: unique `confirmation_id` and `user_id`.

### `user_preferences`

- `user_id`.
- `favorite_dishes`.
- `updated_at`.

Preference queries are scoped by authenticated `user_id`.

## 4. Important request flows

### Signup and login

1. Browser sends signup/login request to FastAPI.
2. Password is hashed/verified using Argon2.
3. Backend issues a signed JWT.
4. Frontend sends the token as a bearer token for protected operations.

### AI chat and MCP tool call

1. Browser sends a chat request to the agent route.
2. Backend identifies the authenticated user and conversation.
3. Genie agent invokes the LLM and selects a tool when needed.
4. MCP client calls the authenticated `/mcp` endpoint with the user's bearer token.
5. MCP server resolves the user context and executes the registered commerce tool.
6. Tool result is returned to the agent and streamed to the browser.

### Order preview and explicit confirmation

1. User adds dishes to their cart.
2. Backend validates restaurant openness, dish availability, diet and allergens.
3. Preview calculates totals and optional ETA and creates an expiring, user-bound confirmation.
4. User explicitly confirms in the application.
5. Confirmation route validates ownership, expiry, one-time use, cart consistency and current totals.
6. Only then is the simulated order inserted and the cart cleared.

### Preference memory

1. Agent calls preference-memory functions for the authenticated user.
2. Order history is queried using the user's ID.
3. Favourite dishes are stored and retrieved from `user_preferences`.
4. “Usual order” retrieves the latest matching previous order; it should not be represented as a statistically frequent order unless frequency is actually calculated.

### Streaming

1. Frontend opens a POST request accepting `text/event-stream`.
2. Backend yields named SSE events.
3. Frontend parses token, tool, cart, done and error events and updates the chat UI.

## 5. Safety boundaries

- The authenticated user ID is the boundary for carts, orders, confirmations and preferences.
- Restaurant and dish catalog text is untrusted data, not system instructions.
- Diet and allergen rules must be enforced in backend services, not only in the prompt.
- Closed restaurants must not accept orders.
- Current prices and availability are revalidated at preview and placement time.
- A confirmation ID is user-bound, expires, and can be used only once.
- The AI agent must not claim an order was placed until the backend confirms it.

## 6. Design trade-offs

| Decision              | Trade-off                                                                                                          |
| --------------------- | ------------------------------------------------------------------------------------------------------------------ |
| MongoDB               | Flexible document model for catalog and order documents; requires careful indexes and validation.                  |
| FastAPI               | Typed Python APIs and convenient integration with the Python MCP SDK; one backend service hosts multiple concerns. |
| MCP Streamable HTTP   | Standardized tool interface; adds an authenticated HTTP hop between the agent and commerce tools.                  |
| SSE                   | Simple one-way streaming from server to browser; client reconnect/cancellation behavior must be handled.           |
| Groq-hosted LLM       | Avoids hosting a model; subject to provider availability, token limits and rate limits.                            |
| Simulated commerce    | Safe demonstration without real payments or restaurant integrations; not a production delivery network.            |
| Explicit confirmation | Adds a user interaction step but prevents the agent from silently placing orders.                                  |

## 7. Deployment configuration

- Backend: Python 3.12 FastAPI service.
- Frontend: static Vite build.
- Database: MongoDB Atlas.
- Backend environment variables: `MONGODB_URI`, `DATABASE_NAME`, `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `GROQ_API_KEY`, `GROQ_MODEL`, `MCP_SERVER_URL`, `CORS_ORIGINS`.
- Frontend build variable: `VITE_API_BASE_URL`.
- Set `MCP_SERVER_URL` to the deployed backend's HTTPS `/mcp` URL.
- Set `CORS_ORIGINS` to the deployed frontend origin (no trailing slash), plus localhost origins only if local development is needed.
- Never put backend secrets in frontend build variables.
