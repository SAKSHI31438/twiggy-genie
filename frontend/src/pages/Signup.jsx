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
    budget: "500",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");

    const name = form.name.trim();
    const email = form.email.trim().toLowerCase();
    const city = form.city.trim();
    const budget = Number(form.budget);

    if (name.length < 2) {
      setError("Name must contain at least 2 characters.");
      return;
    }

    if (
      !email ||
      !email.includes("@") ||
      !email.split("@").at(-1).includes(".")
    ) {
      setError("Please enter a valid email address.");
      return;
    }

    if (form.password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    if (!city || city.length < 2) {
      setError("City must contain at least 2 characters.");
      return;
    }

    if (!Number.isFinite(budget) || budget <= 0) {
      setError("Please enter a valid budget greater than zero.");
      return;
    }

    setLoading(true);

    try {
      await signup({
        name,
        email,
        password: form.password,
        diet: form.diet,
        allergens: form.allergens
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        city,
        budget,
      });

      navigate("/");
    } catch (err) {
      setError(err.message || "Unable to create your account.");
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

        <label htmlFor="signup-name">Full name</label>
        <input
          id="signup-name"
          name="name"
          value={form.name}
          onChange={update}
          minLength={2}
          maxLength={100}
          required
        />

        <label htmlFor="signup-email">Email</label>
        <input
          id="signup-email"
          name="email"
          type="email"
          value={form.email}
          onChange={update}
          required
        />

        <label htmlFor="signup-password">Password</label>
        <input
          id="signup-password"
          name="password"
          type="password"
          value={form.password}
          onChange={update}
          minLength={8}
          maxLength={128}
          required
        />

        <label htmlFor="signup-diet">Diet preference</label>
        <select
          id="signup-diet"
          name="diet"
          value={form.diet}
          onChange={update}
        >
          <option value="veg">Vegetarian</option>
          <option value="nonveg">Non-vegetarian</option>
          <option value="jain">Jain</option>
          <option value="eggetarian">Eggetarian</option>
        </select>

        <label htmlFor="signup-allergens">Allergens (comma separated)</label>
        <input
          id="signup-allergens"
          name="allergens"
          placeholder="peanut, dairy"
          value={form.allergens}
          onChange={update}
        />

        <label htmlFor="signup-city">City</label>
        <input
          id="signup-city"
          name="city"
          value={form.city}
          onChange={update}
          minLength={2}
          maxLength={100}
          required
        />

        <label htmlFor="signup-budget">Default budget (₹)</label>
        <input
          id="signup-budget"
          name="budget"
          type="number"
          min="1"
          step="0.01"
          value={form.budget}
          onChange={update}
          required
        />

        {error && (
          <div className="error-message" role="alert">
            {error.split("\n").map((line, index) => (
              <div key={index}>{line}</div>
            ))}
          </div>
        )}

        <button className="primary-button" type="submit" disabled={loading}>
          {loading ? "Creating account..." : "Create account"}
        </button>

        <p className="auth-switch">
          Already registered? <Link to="/login">Login</Link>
        </p>
      </form>
    </div>
  );
}
