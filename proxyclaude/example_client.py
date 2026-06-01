"""
Example: Using the Claude Proxy as a drop-in OpenAI replacement.

Works with any library or tool that supports the OpenAI API format.
Just point it at http://localhost:8000/v1
"""

import requests

PROXY = "http://localhost:8000"


# ------------------------------------------------------------------
# Option 1: Simple requests (no dependencies beyond `requests`)
# ------------------------------------------------------------------

def example_requests():
    response = requests.post(
        f"{PROXY}/v1/chat/completions",
        json={
            "model": "claude-opus-4-6",
            "messages": [
                {"role": "system", "content": "You are an expert academic reviewer."},
                {"role": "user", "content": "What are the key elements of a good literature review?"},
            ],
        },
        timeout=120,
    )
    data = response.json()
    print(data["choices"][0]["message"]["content"])


# ------------------------------------------------------------------
# Option 2: Using the OpenAI Python SDK
# ------------------------------------------------------------------

def example_openai_sdk():
    from openai import OpenAI

    client = OpenAI(
        base_url=f"{PROXY}/v1",
        api_key="not-needed",  # auth is handled by Claude Code CLI
    )

    response = client.chat.completions.create(
        model="claude-opus-4-6",
        messages=[
            {"role": "system", "content": "You are an expert academic reviewer."},
            {"role": "user", "content": "What are the key elements of a good literature review?"},
        ],
    )
    print(response.choices[0].message.content)


# ------------------------------------------------------------------
# Option 3: Using with LangChain
# ------------------------------------------------------------------

def example_langchain():
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(
        model="claude-opus-4-6",
        base_url=f"{PROXY}/v1",
        api_key="not-needed",
    )
    response = llm.invoke("What are the key elements of a good literature review?")
    print(response.content)


if __name__ == "__main__":
    print("=== Example: requests ===\n")
    example_requests()
