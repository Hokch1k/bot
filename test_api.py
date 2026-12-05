import httpx

# Проверка бесплатной модели
resp = httpx.post(
    "https://ai-gateway.kilo.ai/api/v1/chat/completions",
    json={
        "model": "kilo-auto/free",
        "messages": [{"role": "user", "content": "Привет! Как дела?"}]
    },
    timeout=30
)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text}")
