import requests

url = "https://openrouter.ai/api/v1/key"

headers = {"Authorization": "Bearer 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"}

response = requests.get(url, headers=headers)

print(response.json())