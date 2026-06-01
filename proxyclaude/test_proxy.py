"""
Test script for Claude Pro/Max Proxy.
Run after starting the server with: start.bat
"""

import requests
import json
import sys

PROXY_URL = "http://localhost:8000"


def test_health():
    print("1. Health check...")
    r = requests.get(f"{PROXY_URL}/health", timeout=5)
    r.raise_for_status()
    print(f"   OK: {r.json()}")
    return True


def test_models():
    print("\n2. Listing models...")
    r = requests.get(f"{PROXY_URL}/v1/models", timeout=5)
    r.raise_for_status()
    data = r.json()
    for m in data["data"]:
        print(f"   - {m['id']:40s} {m.get('description', '')}")
    return True


def test_chat(model="claude-sonnet-4-6"):
    print(f"\n3. Chat completion ({model})...")
    r = requests.post(
        f"{PROXY_URL}/v1/chat/completions",
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "Responda em portugues, de forma concisa."},
                {"role": "user", "content": "Diga ola e diga qual modelo voce e, em 1 frase."},
            ],
        },
        timeout=120,
    )
    r.raise_for_status()
    data = r.json()
    content = data["choices"][0]["message"]["content"]
    print(f"   Model: {data['model']}")
    print(f"   Response: {content}")
    return True


def test_openai_compat():
    """Test using the OpenAI Python SDK pointed at the proxy."""
    print("\n4. OpenAI SDK compatibility test...")
    try:
        from openai import OpenAI

        client = OpenAI(base_url=f"{PROXY_URL}/v1", api_key="not-needed")
        response = client.chat.completions.create(
            model="claude-sonnet-4-6",
            messages=[
                {"role": "user", "content": "Say 'proxy works' in Portuguese, nothing else."}
            ],
        )
        content = response.choices[0].message.content
        print(f"   Response: {content}")
        return True
    except ImportError:
        print("   SKIP: openai package not installed (pip install openai)")
        return True
    except Exception as e:
        print(f"   FAIL: {e}")
        return False


def main():
    print("=" * 60)
    print("  Claude Proxy - Test Suite")
    print("=" * 60)
    print()

    tests = [test_health, test_models, test_chat, test_openai_compat]
    results = []

    for test in tests:
        try:
            results.append(test())
        except requests.ConnectionError:
            print(f"   ERRO: Servidor nao encontrado em {PROXY_URL}")
            print(f"   Execute start.bat primeiro!")
            sys.exit(1)
        except Exception as e:
            print(f"   FAIL: {e}")
            results.append(False)

    print()
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"  Resultado: {passed}/{total} testes passaram")
    if all(results):
        print("  Tudo funcionando!")
    print("=" * 60)


if __name__ == "__main__":
    main()
