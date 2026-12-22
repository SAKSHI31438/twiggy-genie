import { useEffect, useState } from "react";
import { commerceAPI } from "../api/client";
import { Package, RefreshCw, MapPin, Copy } from "lucide-react";

export default function MyOrders({ onTrackOrder }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadOrders = async () => {
    try {
      setLoading(true);
      setError("");

      const result = await commerceAPI.orders();
      setOrders(result.orders || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrders();
  }, []);

  const copyOrderId = async (orderId) => {
    try {
      await navigator.clipboard.writeText(orderId);
    } catch {
      setError("Could not copy order ID. Please copy it manually.");
    }
  };

  if (loading) return <p>Loading your orders...</p>;

  return (
    <section className="page-section my-orders-page">
      <div className="section-heading">
        <div>
          <h1>My Orders</h1>
          <p>Your complete food ordering history.</p>
        </div>

        <button className="text-button" onClick={loadOrders}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && <p className="error-text">{error}</p>}

      {!error && orders.length === 0 && (
        <div className="browse-empty">
          <Package size={35} />
          <h3>No orders yet</h3>
          <p>Your placed orders will appear here.</p>
        </div>
      )}

      {orders.map((order) => {
        const orderId = order.order_id || order.id;
        const items = order.items || [];

        return (
          <article className="order-card order-detail-card" key={orderId}>
            <div className="order-card-header">
              <div>
                <h3>{order.restaurant_name || "Restaurant"}</h3>
                <p className="order-id-line">
                  Order ID: <code>{orderId}</code>
                  <button
                    className="copy-order-button"
                    onClick={() => copyOrderId(orderId)}
                    title="Copy order ID"
                  >
                    <Copy size={14} />
                  </button>
                </p>
              </div>

              <span className="order-status">{order.status || "PLACED"}</span>
            </div>

            <div className="ordered-items">
              <h4>Ordered Items ({items.length})</h4>

              {items.length === 0 ? (
                <p>Item details are not available for this order.</p>
              ) : (
                items.map((item, index) => {
                  const quantity = Number(item.quantity || 1);
                  const price = Number(item.price || 0);
                  const lineTotal = Number(item.line_total ?? price * quantity);

                  return (
                    <div
                      className="ordered-item-row"
                      key={item.dish_id || item.id || index}
                    >
                      <div>
                        <strong>
                          {item.name || item.dish_name || "Food item"}
                        </strong>
                        <p>
                          ₹{price.toFixed(2)} × {quantity}
                        </p>
                      </div>

                      <strong>₹{lineTotal.toFixed(2)}</strong>
                    </div>
                  );
                })
              )}
            </div>

            <div className="order-summary">
              <div>
                <span>Subtotal</span>
                <strong>₹{Number(order.subtotal || 0).toFixed(2)}</strong>
              </div>

              <div>
                <span>Delivery Fee</span>
                <strong>₹{Number(order.delivery_fee || 0).toFixed(2)}</strong>
              </div>

              <div>
                <span>Tax</span>
                <strong>₹{Number(order.tax || 0).toFixed(2)}</strong>
              </div>

              <div className="order-grand-total">
                <span>Total Paid</span>
                <strong>
                  ₹{Number(order.total ?? order.grand_total ?? 0).toFixed(2)}
                </strong>
              </div>
            </div>

            <div className="order-card-footer">
              <span>
                <MapPin size={14} />
                {order.created_at
                  ? new Date(order.created_at).toLocaleString()
                  : "Date unavailable"}
              </span>

              <button
                className="primary-button"
                onClick={() => onTrackOrder?.(orderId)}
              >
                Track Order
              </button>
            </div>
          </article>
        );
      })}
    </section>
  );
}
