const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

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

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || data.message || "Something went wrong");
  }

  return data;
}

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

export const agentAPI = {
  chat: (payload) =>
    apiRequest("/api/agent/chat", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  confirmOrder: (payload) =>
    apiRequest("/api/agent/confirm-order", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};

export const commerceAPI = {
  restaurants: (city) =>
    apiRequest(`/api/restaurants/?city=${encodeURIComponent(city || "")}`),

  menu: (restaurantId) => apiRequest(`/api/menus/${restaurantId}`),

  cart: () => apiRequest("/api/cart/"),

  addToCart: (dishId, quantity = 1) =>
    apiRequest("/api/cart/items", {
      method: "POST",
      body: JSON.stringify({ dish_id: dishId, quantity }),
    }),

  removeFromCart: (dishId) =>
    apiRequest(`/api/cart/items/${dishId}`, {
      method: "DELETE",
    }),

  clearCart: () => apiRequest("/api/cart/", { method: "DELETE" }),

  orders: () => apiRequest("/api/orders/"),

  trackOrder: (orderId) => apiRequest(`/api/orders/${orderId}/track`),

  profile: () => apiRequest("/api/users/me"),

  updateProfile: (payload) =>
    apiRequest("/api/users/me", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
};
