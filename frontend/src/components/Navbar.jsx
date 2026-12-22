import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { LogOut, Utensils } from "lucide-react";

export default function Navbar({ activeTab, setActiveTab }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="navbar">
      <Link to="/" className="nav-brand">
        <span className="brand-mark small">T</span>
        <span>Twiggy Genie</span>
      </Link>

      <nav className="nav-links">
        <button
          className={activeTab === "chat" ? "nav-active" : ""}
          onClick={() => setActiveTab("chat")}
        >
          Genie Chat
        </button>

        <button
          className={activeTab === "restaurants" ? "nav-active" : ""}
          onClick={() => setActiveTab("restaurants")}
        >
          Restaurants
        </button>

        <button
          className={activeTab === "tracking" ? "nav-active" : ""}
          onClick={() => setActiveTab("tracking")}
        >
          Track Order
        </button>
      </nav>

      <div className="nav-user">
        <span>{user?.name || user?.email || "Food lover"}</span>
        <button className="icon-button" onClick={handleLogout} title="Logout">
          <LogOut size={18} />
        </button>
      </div>
    </header>
  );
}
