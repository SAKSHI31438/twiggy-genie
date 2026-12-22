import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Signup() {
  const { signup } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    diet: "veg",
    allergens: "",
    city: "Pune",
    budget: 500,
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await signup({
        ...form,
        budget: Number(form.budget),
        allergens: form.allergens
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
      });

      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <form className="auth-card" onSubmit={submit}>
        <div className="brand-mark">T</div>
        <h1>Create your account</h1>
        <p>Let Genie help you discover your next meal.</p>

        <label>Full name</label>
        <input name="name" value={form.name} onChange={update} required />

        <label>Email</label>
        <input
          name="email"
          type="email"
          value={form.email}
          onChange={update}
          required
        />

        <label>Password</label>
        <input
          name="password"
          type="password"
          value={form.password}
          onChange={update}
          required
        />

        <label>Diet preference</label>
        <select name="diet" value={form.diet} onChange={update}>
          <option value="veg">Vegetarian</option>
          <option value="nonveg">Non-vegetarian</option>
          <option value="jain">Jain</option>
          <option value="eggetarian">Eggetarian</option>
        </select>

        <label>Allergens (comma separated)</label>
        <input
          name="allergens"
          placeholder="peanut, dairy"
          value={form.allergens}
          onChange={update}
        />

        <label>City</label>
        <input name="city" value={form.city} onChange={update} required />

        <label>Default budget (₹)</label>
        <input
          name="budget"
          type="number"
          min="1"
          value={form.budget}
          onChange={update}
          required
        />

        {error && <div className="error-message">{error}</div>}

        <button className="primary-button" disabled={loading}>
          {loading ? "Creating account..." : "Create account"}
        </button>

        <p className="auth-switch">
          Already registered? <Link to="/login">Login</Link>
        </p>
      </form>
    </div>
  );
}
