import { useState } from "react";
import { commerceAPI } from "../api/client";

const steps = [
  "PLACED",
  "ACCEPTED",
  "PREPARING",
  "OUT_FOR_DELIVERY",
  "DELIVERED",
];

export default function OrderTracking({ initialOrderId = "" }) {
  const [orderId, setOrderId] = useState(initialOrderId);
  const [order, setOrder] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const trackOrder = async (e) => {
    e?.preventDefault();

    if (!orderId.trim()) {
      setError("Enter an order ID");
      return;
    }

    try {
      setLoading(true);
      setError("");
      const result = await commerceAPI.trackOrder(orderId.trim());
      setOrder(result);
    } catch (err) {
      setOrder(null);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const currentStep = steps.indexOf(order?.status);

  return (
    <section className="page-section">
      <h1>Track Your Order</h1>

      <form onSubmit={trackOrder}>
        <input
          value={orderId}
          onChange={(e) => setOrderId(e.target.value)}
          placeholder="Enter your Order ID"
        />
        <button disabled={loading}>{loading ? "Checking..." : "Track"}</button>
      </form>

      {error && <p className="error-text">{error}</p>}

      {order && (
        <div className="order-card">
          <h3>{order.restaurant_name || "Your order"}</h3>
          <p>Order ID: {order.order_id}</p>
          <p>Status: {order.status}</p>
          <p>ETA: {order.eta_minutes ?? "—"} minutes</p>

          <div className="tracking-steps">
            {steps.map((step, index) => (
              <div
                key={step}
                className={index <= currentStep ? "step active" : "step"}
              >
                {step.replaceAll("_", " ")}
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
