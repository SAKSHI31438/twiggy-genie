import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

const apiRequest = async (url, options = {}) => {
  try {
    const response = await api({
      url,
      ...options,
    });

    return response.data;
  } catch (error) {
    throw error.response?.data || error;
  }
};

export const authAPI = {
  signup: (data) =>
    apiRequest("/api/auth/signup", {
      method: "POST",
      data,
    }),

  login: (data) =>
    apiRequest("/api/auth/login", {
      method: "POST",
      data,
    }),

  me: () => apiRequest("/api/auth/me"),
};

export const profileAPI = {
  get: () => apiRequest("/api/profile/"),

  update: (data) =>
    apiRequest("/api/profile/", {
      method: "PUT",
      data,
    }),
};

export const commerceAPI = {
  // Uses the city saved in the user's profile.
  // No GPS coordinates or live-location parameters.
  restaurants: (city) =>
    apiRequest(`/api/restaurants/?city=${encodeURIComponent(city || "")}`),

  restaurant: (restaurantId) => apiRequest(`/api/restaurants/${restaurantId}`),

  menu: (restaurantId) => apiRequest(`/api/restaurants/${restaurantId}/menu`),

  cart: () => apiRequest("/api/cart/"),

  addToCart: (data) =>
    apiRequest("/api/cart/items", {
      method: "POST",
      data,
    }),

  updateCartItem: (itemId, data) =>
    apiRequest(`/api/cart/items/${itemId}`, {
      method: "PUT",
      data,
    }),

  removeFromCart: (itemId) =>
    apiRequest(`/api/cart/items/${itemId}`, {
      method: "DELETE",
    }),

  checkout: (data) =>
    apiRequest("/api/orders/checkout", {
      method: "POST",
      data,
    }),

  orders: () => apiRequest("/api/orders/"),

  order: (orderId) => apiRequest(`/api/orders/${orderId}`),
};

export default api;
