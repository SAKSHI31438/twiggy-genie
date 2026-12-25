import { useEffect, useState } from "react";
import { commerceAPI } from "../api/client";
import { useAuth } from "../context/AuthContext";

import {
  MapPin,
  Plus,
  Utensils,
  ArrowLeft,
  Star,
  Clock,
  Search,
  LoaderCircle,
} from "lucide-react";

export default function RestaurantBrowser({ onAddedToCart }) {
  const { user, updateUser } = useAuth();

  const [restaurants, setRestaurants] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [dishes, setDishes] = useState([]);

  const [loading, setLoading] = useState(true);
  const [menuLoading, setMenuLoading] = useState(false);
  const [filterLoading, setFilterLoading] = useState(false);

  const [error, setError] = useState("");
  const [adding, setAdding] = useState("");
  const [search, setSearch] = useState("");

  const [mode, setMode] = useState("all");
  const [selectedCity, setSelectedCity] = useState("");

  // --------------------------------------------------
  // NORMALIZE RESTAURANT RESPONSE
  // --------------------------------------------------

  const getRestaurantList = (result) => {
    if (Array.isArray(result)) return result;

    return result?.restaurants || result?.items || [];
  };

  // --------------------------------------------------
  // LOAD ALL RESTAURANTS
  // --------------------------------------------------

  const loadAllRestaurants = async () => {
    try {
      setLoading(true);
      setError("");
      setSearch("");

      // Empty city means all restaurants.
      const result = await commerceAPI.restaurants("");

      setRestaurants(getRestaurantList(result));
      setSelectedCity("");
      setMode("all");
    } catch (err) {
      setError(err.message || "Unable to load restaurants.");
      setRestaurants([]);
    } finally {
      setLoading(false);
    }
  };

  // --------------------------------------------------
  // FILTER USING SAVED PROFILE CITY
  // --------------------------------------------------

  const filterByMyCity = async () => {
    try {
      setFilterLoading(true);
      setLoading(true);
      setError("");

      // Fetch the latest profile directly from backend.
      const profileResponse = await commerceAPI.profile();

      const profile =
        profileResponse?.user || profileResponse?.profile || profileResponse;

      const city = (
        profile?.city ||
        profile?.location?.city ||
        user?.city ||
        ""
      ).trim();

      if (!city) {
        setError(
          "Please add your city in My Profile first and save your changes.",
        );
        setRestaurants([]);
        setMode("city");
        return;
      }

      // Keep AuthContext synchronized with latest profile.
      updateUser?.(profile);

      // Fetch restaurants matching saved profile city.
      const result = await commerceAPI.restaurants(city);

      const list = getRestaurantList(result);

      setRestaurants(list);
      setSelectedCity(city);
      setMode("city");
      setSearch("");

      if (list.length === 0) {
        setError(`No restaurants found in ${city}.`);
      }
    } catch (err) {
      setError(err.message || "Unable to filter restaurants by your city.");
      setRestaurants([]);
    } finally {
      setLoading(false);
      setFilterLoading(false);
    }
  };

  // --------------------------------------------------
  // INITIAL LOAD: ALWAYS SHOW ALL RESTAURANTS
  // --------------------------------------------------

  useEffect(() => {
    loadAllRestaurants();

    // Initial load only.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // --------------------------------------------------
  // OPEN RESTAURANT MENU
  // --------------------------------------------------

  const openMenu = async (restaurant) => {
    setSelectedRestaurant(restaurant);
    setDishes([]);
    setError("");
    setMenuLoading(true);

    try {
      const restaurantId = restaurant.id || restaurant.restaurant_id;

      const result = await commerceAPI.menu(restaurantId);

      setDishes(
        Array.isArray(result) ? result : result.dishes || result.items || [],
      );
    } catch (err) {
      setError(err.message || "Unable to load menu.");
    } finally {
      setMenuLoading(false);
    }
  };

  // --------------------------------------------------
  // ADD DISH TO CART
  // --------------------------------------------------

  const addDish = async (dish) => {
    const dishId = dish.id || dish.dish_id;

    try {
      setAdding(dishId);
      setError("");

      await commerceAPI.addToCart(dishId, 1);

      onAddedToCart?.();
    } catch (err) {
      setError(err.message || "Unable to add item to cart.");
    } finally {
      setAdding("");
    }
  };

  // --------------------------------------------------
  // SEARCH FILTER
  // --------------------------------------------------

  const filteredRestaurants = restaurants.filter((restaurant) => {
    const searchText = search.toLowerCase();

    return (
      restaurant.name?.toLowerCase().includes(searchText) ||
      restaurant.cuisine?.toLowerCase().includes(searchText) ||
      restaurant.city?.toLowerCase().includes(searchText)
    );
  });

  // --------------------------------------------------
  // LOADING SCREEN
  // --------------------------------------------------

  if (loading && !selectedRestaurant) {
    return (
      <section className="browse-section">
        <div className="browse-loading">
          <Utensils size={32} />
          <p>
            {filterLoading
              ? "Finding restaurants in your saved city..."
              : mode === "city"
                ? `Finding restaurants in ${selectedCity || "your city"}...`
                : "Loading all restaurants..."}
          </p>
        </div>
      </section>
    );
  }

  // --------------------------------------------------
  // UI
  // --------------------------------------------------

  return (
    <section className="browse-section">
      <div className="browse-header">
        <div>
          <span className="eyebrow">DISCOVER GOOD FOOD</span>

          <h1>
            {mode === "city"
              ? `Restaurants in ${selectedCity}`
              : "All Restaurants"}
          </h1>

          <p>
            {mode === "city"
              ? `Showing restaurants in your saved city: ${selectedCity}.`
              : "Explore restaurants from all available cities."}
          </p>
        </div>
      </div>

      {!selectedRestaurant && (
        <>
          {/* RESTAURANT FILTER BUTTONS */}

          <div
            className="browse-mode-switch"
            style={{
              display: "flex",
              gap: "12px",
              flexWrap: "wrap",
              margin: "20px 0",
            }}
          >
            <button
              type="button"
              className={`primary-button ${
                mode === "all" ? "" : "secondary-button"
              }`}
              onClick={loadAllRestaurants}
              disabled={loading}
            >
              <Utensils size={16} />
              All Restaurants
            </button>

            <button
              type="button"
              className={`primary-button ${
                mode === "city" ? "" : "secondary-button"
              }`}
              onClick={filterByMyCity}
              disabled={loading || filterLoading}
            >
              {filterLoading ? (
                <LoaderCircle size={16} className="spin" />
              ) : (
                <MapPin size={16} />
              )}

              {filterLoading ? "Filtering..." : "Filter by My City"}
            </button>
          </div>

          {/* SEARCH */}

          <div className="browse-search">
            <Search size={19} />

            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search restaurants or cuisines..."
            />
          </div>

          <div className="browse-count">
            <strong>{filteredRestaurants.length}</strong> restaurants found
            {mode === "city" && selectedCity && <span> in {selectedCity}</span>}
          </div>
        </>
      )}

      {error && <div className="error-message">{error}</div>}

      {/* RESTAURANT MENU */}

      {selectedRestaurant ? (
        <div className="menu-view">
          <button
            className="back-button"
            onClick={() => {
              setSelectedRestaurant(null);
              setDishes([]);
              setError("");
            }}
          >
            <ArrowLeft size={17} />
            Back to restaurants
          </button>

          <div className="selected-restaurant">
            <div className="selected-restaurant-icon">
              <Utensils size={30} />
            </div>

            <div>
              <span className="eyebrow">RESTAURANT MENU</span>

              <h2>{selectedRestaurant.name}</h2>
              <p>{selectedRestaurant.cuisine}</p>

              <div className="restaurant-meta">
                <span>
                  <Star size={14} fill="currentColor" />
                  {selectedRestaurant.rating ?? "—"}
                </span>

                <span>
                  <MapPin size={14} />
                  {selectedRestaurant.city || selectedCity || "India"}
                </span>
              </div>
            </div>
          </div>

          <div className="menu-heading">
            <div>
              <h2>Explore the menu</h2>
              <p>Choose your favourite dishes.</p>
            </div>

            <span>{dishes.length} items</span>
          </div>

          {menuLoading ? (
            <div className="browse-loading">
              <Utensils size={28} />
              <p>Loading menu...</p>
            </div>
          ) : dishes.length === 0 ? (
            <div className="browse-empty">
              <Utensils size={30} />
              <p>No dishes available at the moment.</p>
            </div>
          ) : (
            <div className="food-grid">
              {dishes.map((dish) => {
                const dishId = dish.id || dish.dish_id;

                return (
                  <article className="food-card" key={dishId}>
                    <div className="food-placeholder">
                      <Utensils size={30} />
                    </div>

                    <div className="food-card-body">
                      <div className="food-title-row">
                        <h3>{dish.name}</h3>

                        <span
                          className={`veg-dot ${
                            dish.veg_type === "nonveg"
                              ? "nonveg-dot"
                              : dish.veg_type === "egg"
                                ? "egg-dot"
                                : ""
                          }`}
                          title={dish.veg_type}
                        >
                          ●
                        </span>
                      </div>

                      <p className="food-description">
                        {dish.jain_friendly ? "Jain friendly · " : ""}
                        {dish.prep_minutes
                          ? `${dish.prep_minutes} min preparation`
                          : "Freshly prepared"}
                      </p>

                      <div className="food-card-footer">
                        <strong>₹{dish.price}</strong>

                        <button
                          className="add-button"
                          onClick={() => addDish(dish)}
                          disabled={adding === dishId}
                        >
                          <Plus size={16} />
                          {adding === dishId ? "Adding..." : "Add"}
                        </button>
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      ) : filteredRestaurants.length > 0 ? (
        <div className="restaurant-grid">
          {filteredRestaurants.map((restaurant) => {
            const restaurantId = restaurant.id || restaurant.restaurant_id;

            return (
              <article className="restaurant-card" key={restaurantId}>
                <div className="restaurant-art">
                  <div className="restaurant-art-circle">
                    <Utensils size={35} />
                  </div>

                  <span className="restaurant-art-label">
                    GOOD FOOD · GOOD MOOD
                  </span>
                </div>

                <div className="restaurant-card-body">
                  <div className="restaurant-title">
                    <h3>{restaurant.name}</h3>

                    <span className="rating-pill">
                      <Star size={13} fill="currentColor" />
                      {restaurant.rating ?? "—"}
                    </span>
                  </div>

                  <p className="restaurant-cuisine">
                    {restaurant.cuisine || "Multi-cuisine"}
                  </p>

                  <div className="restaurant-meta">
                    <span>
                      <MapPin size={14} />
                      {restaurant.city || "India"}
                    </span>

                    <span>
                      <Clock size={14} />
                      {restaurant.is_open === false ? "Closed" : "Available"}
                    </span>
                  </div>

                  <button
                    className="primary-button"
                    onClick={() => openMenu(restaurant)}
                  >
                    Explore menu
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      ) : (
        <div className="browse-empty">
          <Utensils size={35} />

          <h3>
            {mode === "city"
              ? `No restaurants found in ${selectedCity || "your city"}`
              : "No restaurants found"}
          </h3>

          <p>
            {mode === "city"
              ? "Try All Restaurants or check your saved city in My Profile."
              : "No restaurants are currently available."}
          </p>
        </div>
      )}
    </section>
  );
}
