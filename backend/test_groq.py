import os

import pytest
from langchain_groq import ChatGroq


@pytest.mark.skipif(
    not os.getenv("RUN_GROQ_LIVE_TEST"),
    reason="Live Groq API test is disabled by default",
)
def test_groq_connection():

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b",
    )

    if not api_key:
        pytest.skip("GROQ_API_KEY is not configured")

    model = ChatGroq(
        model=model_name,
        api_key=api_key,
        temperature=0,
        max_retries=0,
    )

    response = model.invoke(
        "Reply with exactly: Groq connection successful"
    )

    assert response.content