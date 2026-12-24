import { useState, useRef, useEffect } from "react";
import {
  UserRound,
  Bot,
  Send,
  Wrench,
  CheckCircle2,
  LoaderCircle,
  XCircle,
} from "lucide-react";

import { agentAPI } from "../api/client";

function getOrderId(value, depth = 0) {
  if (!value || depth > 6) return null;

  if (typeof value === "string") {
    try {
      return getOrderId(JSON.parse(value), depth + 1);
    } catch {
      return null;
    }
  }

  if (Array.isArray(value)) {
    for (const item of value) {
      const found = getOrderId(item, depth + 1);
      if (found) return found;
    }

    return null;
  }

  if (typeof value === "object") {
    if (value.order_id) {
      return value.order_id;
    }

    for (const item of Object.values(value)) {
      const found = getOrderId(item, depth + 1);
      if (found) return found;
    }
  }

  return null;
}

export default function Chat({ onCartUpdate, onTrackOrder }) {
  const [messages, setMessages] = useState([
    {
      id: "welcome",
      role: "assistant",
      content: "Hi! I'm Twiggy Genie. What would you like to eat today?",
      tools: [],
    },
  ]);

  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [confirmingId, setConfirmingId] = useState(null);

  const [conversationId, setConversationId] = useState(null);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  const updateAssistantMessage = (messageId, updater) => {
    setMessages((previous) =>
      previous.map((message) =>
        message.id === messageId ? updater(message) : message,
      ),
    );
  };

  const sendMessage = async (event) => {
    event?.preventDefault();

    const userMessage = input.trim();

    if (!userMessage || sending) return;

    setInput("");
    setSending(true);

    const userMessageId = crypto.randomUUID();
    const assistantMessageId = crypto.randomUUID();

    setMessages((previous) => [
      ...previous,
      {
        id: userMessageId,
        role: "user",
        content: userMessage,
      },
      {
        id: assistantMessageId,
        role: "assistant",
        content: "",
        tools: [],
        confirmation_id: null,
        requires_additional_confirmation: false,
        high_value_prompted: false,
        order_id: null,
        streaming: true,
      },
    ]);

    try {
      await agentAPI.streamChat(
        {
          message: userMessage,
          conversation_id: conversationId,
        },

        async ({ event: eventName, data }) => {
          // ----------------------------------------
          // CONNECTION
          // ----------------------------------------

          if (eventName === "connected") {
            if (data.conversation_id) {
              setConversationId(data.conversation_id);
            }
          }

          // ----------------------------------------
          // AI TOKEN
          // ----------------------------------------
          else if (eventName === "token") {
            updateAssistantMessage(assistantMessageId, (message) => ({
              ...message,
              content: message.content + (data.text || ""),
            }));
          }

          // ----------------------------------------
          // TOOL STARTED
          // ----------------------------------------
          else if (eventName === "tool_start") {
            updateAssistantMessage(assistantMessageId, (message) => ({
              ...message,
              tools: [
                ...(message.tools || []),
                {
                  tool_call_id: data.tool_call_id,
                  tool: data.tool,
                  arguments: data.arguments,
                  status: "running",
                  result: null,
                },
              ],
            }));
          }

          // ----------------------------------------
          // TOOL RESULT
          // ----------------------------------------
          else if (eventName === "tool_result") {
            updateAssistantMessage(assistantMessageId, (message) => ({
              ...message,
              tools: (message.tools || []).map((tool) => {
                const matches =
                  tool.tool_call_id === data.tool_call_id ||
                  (!data.tool_call_id &&
                    tool.tool === data.tool &&
                    tool.status === "running");

                return matches
                  ? {
                      ...tool,
                      status: data.status === "error" ? "error" : "success",
                      result: data.result,
                    }
                  : tool;
              }),
            }));
          }

          // ----------------------------------------
          // CART REFRESH
          // ----------------------------------------
          else if (eventName === "cart_update") {
            try {
              await onCartUpdate?.();
            } catch (error) {
              console.error("Cart refresh failed:", error);
            }
          }

          // ----------------------------------------
          // FINAL RESPONSE
          // ----------------------------------------
          else if (eventName === "done") {
            updateAssistantMessage(assistantMessageId, (message) => ({
              ...message,
              content: message.content || data.reply || "Done.",
              confirmation_id: data.confirmation_id || null,
              requires_additional_confirmation:
                data.requires_additional_confirmation === true,
              high_value_prompted: false,
              streaming: false,
            }));
          }

          // ----------------------------------------
          // STREAM ERROR
          // ----------------------------------------
          else if (eventName === "error") {
            updateAssistantMessage(assistantMessageId, (message) => ({
              ...message,
              content:
                message.content +
                (message.content ? "\n\n" : "") +
                `Sorry, something went wrong: ${
                  data.message || "Unknown error"
                }`,
              streaming: false,
            }));
          }
        },
      );
    } catch (error) {
      updateAssistantMessage(assistantMessageId, (message) => ({
        ...message,
        content:
          message.content || `Unable to connect to Genie: ${error.message}`,
        streaming: false,
      }));
    } finally {
      setSending(false);
      inputRef.current?.focus();
    }
  };

  // ------------------------------------------------
  // EXPLICIT ORDER CONFIRMATION
  // ------------------------------------------------

  const confirmOrder = async (
    messageId,
    confirmationId,
    requiresAdditionalConfirmation,
    highValuePrompted,
  ) => {
    if (!confirmationId || confirmingId) return;

    // First click only asks for the additional confirmation.
    if (requiresAdditionalConfirmation && !highValuePrompted) {
      updateAssistantMessage(messageId, (message) => ({
        ...message,
        high_value_prompted: true,
      }));
      return;
    }

    setConfirmingId(messageId);

    try {
      const response = await agentAPI.confirmOrder({
        confirmation_id: confirmationId,
        confirmed: true,
        high_value_confirmed: requiresAdditionalConfirmation ? true : false,
      });

      const orderId = getOrderId(response);

      updateAssistantMessage(messageId, (message) => ({
        ...message,
        order_id: orderId,
        confirmation_id: null,
        order_placed: true,
        content:
          message.content + "\n\nYour order has been placed successfully!",
      }));

      await onCartUpdate?.();
    } catch (error) {
      updateAssistantMessage(messageId, (message) => ({
        ...message,
        content:
          message.content + `\n\nUnable to place your order: ${error.message}`,
      }));
    } finally {
      setConfirmingId(null);
    }
  };

  // ------------------------------------------------
  // RENDER
  // ------------------------------------------------

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.map((message) => (
          <div key={message.id} className={`message ${message.role}`}>
            <div className="message-avatar">
              {message.role === "user" ? (
                <UserRound size={19} />
              ) : (
                <Bot size={19} />
              )}
            </div>

            <div className="message-content">
              <div className="message-bubble">
                <p>{message.content}</p>

                {message.streaming && !message.content && (
                  <span className="typing-indicator">Genie is thinking...</span>
                )}
              </div>

              {/* TOOL EXECUTION TRACE */}

              {message.tools?.length > 0 && (
                <div className="tool-trace">
                  <div className="tool-trace-heading">
                    <Wrench size={15} />
                    <strong>AI Tool Execution</strong>
                  </div>

                  {message.tools.map((tool, index) => (
                    <div
                      className="tool-trace-item"
                      key={tool.tool_call_id || `${tool.tool}-${index}`}
                    >
                      <div className="tool-trace-title">
                        <span>{tool.tool}</span>

                        {tool.status === "running" && (
                          <span className="tool-status running">
                            <LoaderCircle size={13} />
                            Running
                          </span>
                        )}

                        {tool.status === "success" && (
                          <span className="tool-status success">
                            <CheckCircle2 size={13} />
                            Completed
                          </span>
                        )}

                        {tool.status === "error" && (
                          <span className="tool-status error">
                            <XCircle size={13} />
                            Failed
                          </span>
                        )}
                      </div>

                      {tool.result && (
                        <details>
                          <summary>View tool result</summary>
                          <pre>{tool.result}</pre>
                        </details>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* ORDER CONFIRMATION */}

              {message.confirmation_id && (
                <div className="order-reference">
                  <h4>Order Preview Ready</h4>

                  <p>Confirmation ID:</p>
                  <code>{message.confirmation_id}</code>

                  {message.requires_additional_confirmation &&
                    !message.high_value_prompted && (
                      <p>
                        This order exceeds ₹2,000. Please review the amount
                        carefully. The app will ask for one additional
                        confirmation.
                      </p>
                    )}

                  {message.requires_additional_confirmation &&
                    message.high_value_prompted && (
                      <p>
                        <strong>Additional confirmation required:</strong>
                        You are confirming an order above ₹2,000. Please click
                        below only if you want to proceed.
                      </p>
                    )}

                  <button
                    onClick={() =>
                      confirmOrder(
                        message.id,
                        message.confirmation_id,
                        message.requires_additional_confirmation,
                        message.high_value_prompted,
                      )
                    }
                    disabled={confirmingId === message.id}
                  >
                    {confirmingId === message.id
                      ? "Placing Order..."
                      : message.requires_additional_confirmation &&
                          message.high_value_prompted
                        ? "I Confirm – Place Order"
                        : message.requires_additional_confirmation
                          ? "Review & Continue"
                          : "Confirm & Place Order"}
                  </button>
                </div>
              )}

              {/* ORDER PLACED */}

              {message.order_placed && (
                <div className="order-reference">
                  <h4>Order Placed Successfully</h4>

                  {message.order_id ? (
                    <>
                      <p>Order ID:</p>

                      <code>{message.order_id}</code>

                      <button onClick={() => onTrackOrder?.(message.order_id)}>
                        Track This Order
                      </button>
                    </>
                  ) : (
                    <p>
                      Your order was submitted. Check My Orders for its order
                      ID.
                    </p>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        <div ref={messagesEndRef} />
      </div>

      {/* MESSAGE INPUT */}

      <form className="chat-input-area" onSubmit={sendMessage}>
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Ask Genie in English or Hinglish..."
          disabled={sending}
        />

        <button type="submit" disabled={sending || !input.trim()}>
          {sending ? <LoaderCircle size={18} /> : <Send size={18} />}

          <span>{sending ? "Sending" : "Send"}</span>
        </button>
      </form>
    </div>
  );
}
