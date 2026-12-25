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
  Navigation,
  LoaderCircle,
} from "lucide-react";

const NEARBY_RADIUS_KM = 10;

function getCurrentPosition() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("Your browser does not support location detection."));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        resolve({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          radiusKm: NEARBY_RADIUS_KM,
        });
      },
      (error) => {
        let message = "Unable to detect your location.";

        if (error.code === error.PERMISSION_DENIED) {
          message =
            "Location permission denied. Please allow location access in your browser settings.";
        } else if (error.code === error.POSITION_UNAVAILABLE) {
          message = "Your current location is unavailable.";
        } else if (error.code === error.TIMEOUT) {
          message = "Location request timed out. Please try again.";
        }

        reject(new Error(message));
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      },
    );
  });
}

async function getLocationLabel(latitude, longitude) {
  try {
    const params = new URLSearchParams({
      format: "jsonv2",
      lat: String(latitude),
      lon: String(longitude),
      zoom: "18",
      addressdetails: "1",
    });

    const response = await fetch(
      `https://nominatim.openstreetmap.org/reverse?${params}`,
      {
        headers: {
          Accept: "application/json",
          "Accept-Language": "en",
        },
      },
    );

    if (!response.ok) {
      throw new Error("Unable to identify your area.");
    }

    const data = await response.json();
    const address = data.address || {};

    const parts = [
      address.road,
      address.neighbourhood || address.suburb,
      address.city || address.town || address.village,
    ].filter(Boolean);

    if (parts.length) {
      return [...new Set(parts)].join(", ");
    }

    return data.display_name || "Your detected location";
  } catch {
    return `${latitude.toFixed(5)}, ${longitude.toFixed(5)}`;
  }
}

export default function RestaurantBrowser({ onAddedToCart }) {
  const { user } = useAuth();

  const city = user?.city?.trim() || "";

  const [restaurants, setRestaurants] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [dishes, setDishes] = useState([]);

  const [loading, setLoading] = useState(true);
  const [menuLoading, setMenuLoading] = useState(false);
  const [locationLoading, setLocationLoading] = useState(false);

  const [error, setError] = useState("");
  const [adding, setAdding] = useState("");
  const [search, setSearch] = useState("");

  const [mode, setMode] = useState("all");
  const [userLocation, setUserLocation] = useState(null);
  const [locationLabel, setLocationLabel] = useState("");

  // --------------------------------------------------
  // LOAD ALL RESTAURANTS
  // --------------------------------------------------

  const loadAllRestaurants = async () => {
    try {
      setLoading(true);
      setError("");

      const result = await commerceAPI.restaurants(city);

      const list = Array.isArray(result)
        ? result
        : result.restaurants || result.items || [];

      const cityRestaurants = city
        ? list.filter(
            (restaurant) =>
              (restaurant.city || "").trim().toLowerCase() ===
              city.toLowerCase(),
          )
        : list;

      setRestaurants(cityRestaurants);
      setMode("all");
      setUserLocation(null);
      setLocationLabel("");
    } catch (err) {
      setError(err.message || "Unable to load restaurants.");
      setRestaurants([]);
    } finally {
      setLoading(false);
    }
  };

  // --------------------------------------------------
  // LOAD NEARBY RESTAURANTS
  // --------------------------------------------------

  const loadNearbyRestaurants = async () => {
    try {
      setLocationLoading(true);
      setLoading(true);
      setError("");

      const location = await getCurrentPosition();

      const label = await getLocationLabel(
        location.latitude,
        location.longitude,
      );

      const result = await commerceAPI.restaurants(city, location);

      const list = Array.isArray(result)
        ? result
        : result.restaurants || result.items || [];

      setRestaurants(list);
      setUserLocation(location);
      setLocationLabel(label);
      setMode("nearby");
      setSearch("");

      if (list.length === 0) {
        setError(
          `No restaurants found within ${NEARBY_RADIUS_KM} km of your location.`,
        );
      }
    } catch (err) {
      setError(err.message || "Unable to find nearby restaurants.");
    } finally {
      setLoading(false);
      setLocationLoading(false);
    }
  };

  // --------------------------------------------------
  // INITIAL LOAD
  // --------------------------------------------------

  useEffect(() => {
    loadAllRestaurants();
    // Load the complete restaurant list on page entry.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [city]);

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
      setError(err.message);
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
      setError(err.message);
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
      restaurant.cuisine?.toLowerCase().includes(searchText)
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
            {locationLoading
              ? "Detecting your location and finding nearby restaurants..."
              : `Finding restaurants in ${city || "your city"}...`}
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
            {mode === "nearby" ? "Restaurants Near Me" : "All Restaurants"}
          </h1>

          <p>
            {mode === "nearby"
              ? `Restaurants within ${NEARBY_RADIUS_KM} km of your current location.`
              : "Explore restaurants and discover something delicious."}
          </p>
        </div>

        {mode === "nearby" && locationLabel && (
          <div className="browse-location">
            <MapPin size={17} />
            <span>{locationLabel}</span>
          </div>
        )}
      </div>

      {!selectedRestaurant && (
        <>
          {/* RESTAURANT MODE SWITCH */}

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
                mode === "nearby" ? "" : "secondary-button"
              }`}
              onClick={loadNearbyRestaurants}
              disabled={loading || locationLoading}
            >
              {locationLoading ? (
                <LoaderCircle size={16} className="spin" />
              ) : (
                <Navigation size={16} />
              )}

              {locationLoading ? "Finding Near Me..." : "Restaurants Near Me"}
            </button>
          </div>

          {/* LOCATION TAG ONLY IN NEARBY MODE */}

          {mode === "nearby" && userLocation && (
            <div
              className="browse-location"
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "8px",
                marginBottom: "18px",
                padding: "10px 14px",
                borderRadius: "10px",
              }}
            >
              <MapPin size={17} />
              <span>
                <strong>Your Location:</strong> {locationLabel}
              </span>
            </div>
          )}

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
            {mode === "nearby" && <span> within {NEARBY_RADIUS_KM} km</span>}
          </div>
        </>
      )}

      {error && <div className="error-message">{error}</div>}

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
                  {selectedRestaurant.city || city}
                </span>

                {selectedRestaurant.distance_km != null && (
                  <span>
                    <Navigation size={14} />
                    {selectedRestaurant.distance_km} km away
                  </span>
                )}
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
                      {restaurant.city || city || "India"}
                    </span>

                    <span>
                      <Clock size={14} />
                      {restaurant.is_open === false ? "Closed" : "Available"}
                    </span>
                  </div>

                  {mode === "nearby" && restaurant.distance_km != null && (
                    <p
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "6px",
                        margin: "10px 0",
                        fontSize: "13px",
                      }}
                    >
                      <Navigation size={14} />
                      {restaurant.distance_km} km away
                      {restaurant.delivery_eta_minutes != null &&
                        ` · ${restaurant.delivery_eta_minutes} min delivery`}
                    </p>
                  )}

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
            {mode === "nearby"
              ? "No nearby restaurants found"
              : `No restaurants found in ${city || "this location"}`}
          </h3>

          <p>
            {mode === "nearby"
              ? "Try again from another location or switch to All Restaurants."
              : "Try changing your delivery city in My Profile."}
          </p>
        </div>
      )}
    </section>
  );
}
