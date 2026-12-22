from app.core.config import GROQ_API_KEY, GROQ_MODEL

from importlib import import_module

ChatGroq = import_module("langchain_groq").ChatGroq


model = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0.2
)

response = model.invoke(
    "Hello! Explain what an MCP server does in two sentences."
)

print(response.content)