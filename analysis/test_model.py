import requests

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5:1.5b",
        "prompt": 'هل "عرض ال ٦ قطع" و "عرض ست قطع" نفس المنتج؟ جاوب بكلمة نعم أو لا.',
        "stream": False,
    },
)
print(response.json()["response"])