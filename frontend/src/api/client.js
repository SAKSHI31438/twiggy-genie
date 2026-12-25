const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function formatApiError(
  data,
  fallback = "Something went wrong. Please try again.",
) {
  const detail = data?.detail;

  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === "string") return item;

        const field = Array.isArray(item.loc)
          ? item.loc.filter((part) => part !== "body").join(" → ")
          : "";

        const message = item.msg || item.message || "Invalid value";
        return field ? `${field}: ${message}` : message;
      })
      .join("\n");
  }

  if (typeof detail === "string") return detail;
  if (typeof data?.message === "string") return data.message;
  if (typeof data === "string" && data.trim()) return data;

  return fallback;
}

async function readResponse(response) {
  const text = await response.text();

  if (!text) return {};

  try {
    return JSON.parse(text);
  } catch {
    return { message: text };
  }
}

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem("twiggy_token");

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  const data = await readResponse(response);

  if (!response.ok) {
    throw new Error(
      formatApiError(data, `Request failed (${response.status})`),
    );
  }

  return data;
}

// --------------------------------------------------
// SSE STREAM READER
// --------------------------------------------------

async function streamRequest(endpoint, payload, onEvent, signal) {
  const token = localStorage.getItem("twiggy_token");

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) {
    const errorData = await readResponse(response);

    throw new Error(
      formatApiError(
        errorData,
        `Unable to connect to Genie (${response.status})`,
      ),
    );
  }

  if (!response.body) {
    throw new Error("Streaming is not supported by this response");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";

  const processEvent = (rawEvent) => {
    if (!rawEvent.trim()) return;

    let eventName = "message";
    const dataLines = [];

    for (const line of rawEvent.split(/\r?\n/)) {
      if (line.startsWith(":")) continue;

      if (line.startsWith("event:")) {
        eventName = line.slice(6).trim();
      } else if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }

    if (!dataLines.length) return;

    const rawData = dataLines.join("\n");

    let data;

    try {
      data = JSON.parse(rawData);
    } catch {
      data = { text: rawData };
    }

    onEvent?.({ event: eventName, data });
  };

  try {
    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split(/\r?\n\r?\n/);
      buffer = events.pop() || "";

      events.forEach(processEvent);
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      processEvent(buffer);
    }
  } finally {
    reader.releaseLock();
  }
}

// --------------------------------------------------
// AUTH APIs
// --------------------------------------------------

export const authAPI = {
  signup: (payload) =>
    apiRequest("/api/auth/signup", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload) =>
    apiRequest("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};

// --------------------------------------------------
// AGENT APIs
// --------------------------------------------------

export const agentAPI = {
  chat: (payload) =>
    apiRequest("/api/agent/chat", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  streamChat: (payload, onEvent, signal) =>
    streamRequest("/api/agent/chat/stream", payload, onEvent, signal),

  confirmOrder: (payload) =>
    apiRequest("/api/agent/confirm-order", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};

// --------------------------------------------------
// COMMERCE APIs
// --------------------------------------------------

export const commerceAPI = {
  restaurants: (city, location = null) => {
    const params = new URLSearchParams();

    if (city) {
      params.set("city", city);
    }

    if (
      location &&
      Number.isFinite(location.latitude) &&
      Number.isFinite(location.longitude)
    ) {
      params.set("user_lat", String(location.latitude));
      params.set("user_lng", String(location.longitude));
      params.set("radius_km", String(location.radiusKm || 10));
    }

    const query = params.toString();

    return apiRequest(`/api/restaurants/${query ? `?${query}` : ""}`);
  },

  menu: (restaurantId) =>
    apiRequest(`/api/menus/${encodeURIComponent(restaurantId)}`),

  cart: () => apiRequest("/api/cart/"),

  addToCart: (dishId, quantity = 1) =>
    apiRequest("/api/cart/items", {
      method: "POST",
      body: JSON.stringify({
        dish_id: dishId,
        quantity,
      }),
    }),

  removeFromCart: (dishId) =>
    apiRequest(`/api/cart/items/${encodeURIComponent(dishId)}`, {
      method: "DELETE",
    }),

  clearCart: () =>
    apiRequest("/api/cart/", {
      method: "DELETE",
    }),

  orders: () => apiRequest("/api/orders/"),

  trackOrder: (orderId) =>
    apiRequest(`/api/orders/${encodeURIComponent(orderId)}/track`),

  profile: () => apiRequest("/api/users/me"),

  updateProfile: (payload) =>
    apiRequest("/api/users/me", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
};
