import { useEffect, useState } from "react";
import { commerceAPI } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Profile() {
  const { updateUser } = useAuth();

  const [profile, setProfile] = useState({
    name: "",
    email: "",
    diet: "veg",
    allergens: "",
    city: "",
    budget: 500,
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);

  useEffect(() => {
    let active = true;

    async function loadProfile() {
      try {
        const data = await commerceAPI.profile();
        const user = data.user || data;

        if (!active) return;

        const loadedProfile = {
          name: user.name || "",
          email: user.email || "",
          diet: user.diet || "veg",
          allergens: (user.allergens || []).join(", "),
          city: user.city || "",
          budget: user.budget ?? 500,
        };

        setProfile(loadedProfile);
        updateUser(user);
      } catch (error) {
        if (active) {
          setMessage(error.message);
          setIsError(true);
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadProfile();

    return () => {
      active = false;
    };
  }, []);

  const updateField = (e) => {
    setProfile((previous) => ({
      ...previous,
      [e.target.name]: e.target.value,
    }));
  };

  const saveProfile = async (e) => {
    e.preventDefault();

    try {
      setSaving(true);
      setMessage("");
      setIsError(false);

      const payload = {
        name: profile.name.trim(),
        diet: profile.diet,
        allergens: profile.allergens
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        city: profile.city.trim(),
        budget: Number(profile.budget),
      };

      const result = await commerceAPI.updateProfile(payload);
      const updatedProfile = result.user || result;

      updateUser({
        ...updatedProfile,
        ...payload,
        email: updatedProfile.email || profile.email,
      });

      setMessage(
        "Profile updated! Restaurants will now use your selected city.",
      );
    } catch (error) {
      setMessage(error.message);
      setIsError(true);
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p>Loading profile...</p>;

  return (
    <section className="page-section profile-page">
      <h1>My Profile</h1>
      <p>Manage your account and food delivery preferences.</p>

      <form onSubmit={saveProfile}>
        <label>Name</label>
        <input
          name="name"
          value={profile.name}
          onChange={updateField}
          required
        />

        <label>Email</label>
        <input value={profile.email} disabled />

        <label>Food Preference</label>
        <select name="diet" value={profile.diet} onChange={updateField}>
          <option value="veg">Vegetarian</option>
          <option value="nonveg">Non-Vegetarian</option>
          <option value="jain">Jain</option>
          <option value="eggetarian">Eggetarian</option>
        </select>

        <label>Allergens (comma-separated)</label>
        <input
          name="allergens"
          value={profile.allergens}
          onChange={updateField}
          placeholder="peanut, dairy"
        />

        <label>Delivery City</label>
        <input
          name="city"
          value={profile.city}
          onChange={updateField}
          placeholder="e.g. Mumbai, Pune, Delhi"
          required
        />

        <label>Default Budget (₹)</label>
        <input
          type="number"
          name="budget"
          min="1"
          value={profile.budget}
          onChange={updateField}
          required
        />

        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save Changes"}
        </button>
      </form>

      {message && (
        <p className={isError ? "error-text" : "success-text"}>{message}</p>
      )}
    </section>
  );
}
