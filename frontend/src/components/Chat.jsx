import { useState } from "react";
import { agentAPI, commerceAPI } from "../api/client";
import { UserRound, Bot } from "lucide-react";

// Extract Order ID from different possible backend response formats.
function extractOrderId(value, depth = 0) {
  if (!value || depth > 6) return null;

  if (typeof value === "string") {
    try {
      return extractOrderId(JSON.parse(value), depth + 1);
    } catch {
      return null;
    }
  }

  if (Array.isArray(value)) {
    for (const item of value) {
      const found = extractOrderId(item, depth + 1);
      if (found) return found;
    }
    return null;
  }

  if (typeof value !== "object") return null;

  const directId =
    value.order_id ||
    value.orderId ||
    value.order?.order_id ||
    value.order?.orderId ||
    value.order?.id;

  if (directId) return String(directId);

  // MCP and API responses can wrap the actual result.
  const possibleContainers = [
    value.data,
    value.result,
    value.structuredContent,
    value.content,
    value.order,
    value.response,
  ];

  for (const item of possibleContainers) {
    const found = extractOrderId(item, depth + 1);
    if (found) return found;
  }

  // MCP text responses sometimes contain JSON.
  if (typeof value.text === "string") {
    const found = extractOrderId(value.text, depth + 1);
    if (found) return found;
  }

  return null;
}

// Fallback: retrieve the latest order saved for this user.
async function getLatestOrderId() {
  const response = await commerceAPI.orders();

  const orders = Array.isArray(response)
    ? response
    : response?.orders || response?.data?.orders || response?.data || [];

  if (!Array.isArray(orders) || orders.length === 0) {
    return null;
  }

  const latestOrder = orders[0];

  return latestOrder.order_id || latestOrder.orderId || latestOrder.id || null;
}

export default function Chat({ onCartUpdate, onTrackOrder }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hi! I'm Twiggy Genie. What would you like to eat today?",
    },
  ]);

  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [conversationId] = useState(() => crypto.randomUUID());

  const sendMessage = async () => {
    if (!message.trim() || loading) return;

    const currentMessage = message.trim();

    setMessages((prev) => [...prev, { role: "user", content: currentMessage }]);

    setMessage("");
    setLoading(true);

    try {
      const result = await agentAPI.chat({
        message: currentMessage,
        conversation_id: conversationId,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: result.reply,
          confirmationId: result.confirmation_id || null,
        },
      ]);

      onCartUpdate?.();
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error: ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const confirmOrder = async (confirmationId, index) => {
    if (loading || !confirmationId) return;

    setLoading(true);

    // Mark the confirmation as being processed immediately.
    setMessages((prev) =>
      prev.map((item, i) =>
        i === index ? { ...item, confirming: true } : item,
      ),
    );

    try {
      const result = await agentAPI.confirmOrder({
        confirmation_id: confirmationId,
        confirmed: true,
      });

      // First try to get the ID directly from the response.
      let orderId = extractOrderId(result);

      // If missing, retrieve the latest saved order.
      if (!orderId) {
        try {
          orderId = await getLatestOrderId();
        } catch (lookupError) {
          console.error("Could not retrieve latest order:", lookupError);
        }
      }

      setMessages((prev) =>
        prev.map((item, i) =>
          i === index
            ? {
                ...item,
                confirmationId: null,
                confirming: false,
                orderId: orderId || null,
                orderPlaced: true,
                content: orderId
                  ? "Your order has been placed successfully!"
                  : "Your order appears to be placed successfully. Please check My Orders to view its Order ID.",
              }
            : item,
        ),
      );

      onCartUpdate?.();
    } catch (error) {
      // Do not automatically retry: the backend may already have placed it.
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `We could not verify the order status: ${error.message}. Please check My Orders before trying again.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.map((item, index) => (
          <div key={index} className={`message ${item.role}`}>
            <div className="message-avatar">
              {item.role === "user" ? (
                <UserRound size={19} />
              ) : (
                <Bot size={20} />
              )}
            </div>

            <div className="message-bubble">
              <p>{item.content}</p>

              {item.confirmationId && (
                <div className="order-reference">
                  <p>
                    <strong>Order Confirmation ID</strong>
                  </p>

                  <code>{item.confirmationId}</code>

                  <button
                    disabled={loading || item.confirming}
                    onClick={() => confirmOrder(item.confirmationId, index)}
                  >
                    {item.confirming
                      ? "Placing Order..."
                      : "Confirm and Place Order"}
                  </button>
                </div>
              )}

              {item.orderId && (
                <div className="order-reference">
                  <p>
                    <strong>Your Order ID</strong>
                  </p>

                  <code>{item.orderId}</code>

                  <button onClick={() => onTrackOrder?.(item.orderId)}>
                    Track This Order
                  </button>
                </div>
              )}

              {item.orderPlaced && !item.orderId && (
                <div className="order-reference">
                  <p>Your order details are available in My Orders.</p>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <p className="typing-indicator">
            Twiggy is processing your request...
          </p>
        )}
      </div>

      <div className="chat-input-area">
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          placeholder="Ask Twiggy to find your favourite food..."
          disabled={loading}
        />

        <button onClick={sendMessage} disabled={loading || !message.trim()}>
          Send
        </button>
      </div>
    </div>
  );
}
