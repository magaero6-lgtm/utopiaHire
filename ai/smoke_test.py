import json
import os

from dotenv import load_dotenv

import ollama

load_dotenv('ai/.env.ai')

model_name = os.getenv('AI_MODEL', 'llama3.1')
message = {
    "role": "user",
    "content": "Hello from AI workspace.",
}

response = ollama.chat(model=model_name, messages=[message])

try:
    payload = response.model_dump()
except AttributeError:
    payload = response

print(json.dumps(payload, indent=2)[:800])
