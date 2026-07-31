import os
from dotenv import load_dotenv
import httpx
import asyncio

load_dotenv(override=True)

models_to_test = [
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-2.0-flash-lite-001"
]

async def test_model(client, api_key, model_name):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": "Say hi"}]}]
    }
    response = await client.post(url, json=payload)
    print(f"[{model_name}] Status: {response.status_code}")
    if response.status_code != 200:
        error = response.json().get("error", {})
        print(f"  -> {error.get('status')}: {error.get('message')}")
    return response.status_code == 200

async def test():
    api_key = os.getenv("GEMINI_API_KEY", "")
    print(f"Using API Key: {api_key}")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for model in models_to_test:
            success = await test_model(client, api_key, model)
            if success:
                print(f"SUCCESS: {model} works!")
                return
            await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(test())
