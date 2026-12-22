import { useState } from "react";
import { Routes, Route, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "./context/AuthContext";

import Chat from "./components/Chat";
import CartPanel from "./components/CartPanel";
import RestaurantBrowser from "./components/RestaurantBrowser";
import OrderTracking from "./components/OrderTracking";
import MyOrders from "./pages/MyOrders";
import Profile from "./pages/Profile";
import Login from "./pages/Login";
import Signup from "./pages/Signup";

function Dashboard() {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const [page, setPage] = useState("chat");
  const [cartRefresh, setCartRefresh] = useState(0);
  const [trackingOrderId, setTrackingOrderId] = useState("");

  const refreshCart = () => {
    setCartRefresh((value) => value + 1);
  };

  const openTracking = (id) => {
    setTrackingOrderId(id || "");
    setPage("tracking");
  };

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <div className="app-layout">
      <header className="app-navbar">
        <h2>Twiggy Genie</h2>

        <nav>
          {[
            ["chat", "Chat"],
            ["restaurants", "Restaurants"],
            ["orders", "My Orders"],
            ["tracking", "Track Order"],
            ["profile", "Profile"],
          ].map(([id, label]) => (
            <button
              key={id}
              className={page === id ? "active-tab" : ""}
              onClick={() => setPage(id)}
            >
              {label}
            </button>
          ))}

          <button onClick={handleLogout}>Logout</button>
        </nav>
      </header>

      <main className="dashboard-content">
        {page === "chat" && (
          <div className="chat-dashboard">
            <Chat onCartUpdate={refreshCart} onTrackOrder={openTracking} />
            <CartPanel refreshKey={cartRefresh} />
          </div>
        )}

        {page === "restaurants" && (
          <RestaurantBrowser onAddedToCart={refreshCart} />
        )}

        {page === "orders" && <MyOrders onTrackOrder={openTracking} />}

        {page === "tracking" && (
          <OrderTracking initialOrderId={trackingOrderId} />
        )}

        {page === "profile" && <Profile />}
      </main>
    </div>
  );
}

function ProtectedDashboard() {
  const { token } = useAuth();

  return token ? <Dashboard /> : <Navigate to="/login" replace />;
}

function PublicRoute({ children }) {
  const { token } = useAuth();

  return token ? <Navigate to="/" replace /> : children;
}

export default function App() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        }
      />

      <Route
        path="/signup"
        element={
          <PublicRoute>
            <Signup />
          </PublicRoute>
        }
      />

      <Route path="/" element={<ProtectedDashboard />} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
