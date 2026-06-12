import os
import requests

api_key = "GROQ_API_KEY"
url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "llama-3.1-8b-instant",
    "messages": [
        {"role": "user", "content": "Hello! Reply with 'OK' if you can read this."}
    ],
    "max_tokens": 10
}

try:
    response = requests.post(url, json=payload, headers=headers)
    print("Status code:", response.status_code)
    print("Response JSON:", response.json())
except Exception as e:
    print("Error querying Groq:", e)
