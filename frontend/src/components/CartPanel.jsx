import { useEffect, useState } from "react";
import { commerceAPI } from "../api/client";

export default function CartPanel({ refreshKey = 0 }) {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadCart = async () => {
    try {
      setLoading(true);
      const data = await commerceAPI.cart();
      setCart(data);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCart();
  }, [refreshKey]);

  const removeItem = async (dishId) => {
    try {
      await commerceAPI.removeFromCart(dishId);
      await loadCart();
    } catch (err) {
      setError(err.message);
    }
  };

  const clearCart = async () => {
    if (!window.confirm("Remove all items from your cart?")) return;

    try {
      await commerceAPI.clearCart();
      await loadCart();
    } catch (err) {
      setError(err.message);
    }
  };

  const items = cart?.items || [];

  return (
    <section className="cart-panel">
      <div className="section-heading">
        <h2>Your Cart</h2>
        {items.length > 0 && (
          <button className="text-button" onClick={clearCart}>
            Clear Cart
          </button>
        )}
      </div>

      {loading && <p>Loading cart...</p>}
      {error && <p className="error-text">{error}</p>}

      {!loading && items.length === 0 && (
        <p>Your cart is empty. Let's find something delicious!</p>
      )}

      {items.map((item) => {
        const dishId = item.dish_id || item.id;
        const name = item.name || item.dish_name || "Food item";

        return (
          <div className="cart-item" key={dishId}>
            <div>
              <strong>{name}</strong>
              <p>Quantity: {item.quantity}</p>
              <p>₹{item.line_total ?? item.price ?? 0}</p>
            </div>

            <button
              className="remove-button"
              onClick={() => removeItem(dishId)}
            >
              Remove
            </button>
          </div>
        );
      })}

      {cart && items.length > 0 && (
        <div className="cart-total">
          <p>Subtotal: ₹{cart.subtotal ?? 0}</p>
          <p>Delivery: ₹{cart.delivery_fee ?? 0}</p>
          <p>Tax: ₹{cart.tax ?? 0}</p>
          <h3>Total: ₹{cart.total ?? 0}</h3>
        </div>
      )}
    </section>
  );
}
