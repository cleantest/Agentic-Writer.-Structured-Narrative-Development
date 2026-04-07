import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

api_key = os.getenv("VENICE_API_KEY")
if not api_key:
    raise ValueError("VENICE_API_KEY not found in .env")

# Initialize client
client = OpenAI(
    base_url="https://api.venice.ai/api/v1",
    api_key=api_key,
)

# Send request
response = client.chat.completions.create(
    model="venice-uncensored",
    messages=[
        {"role": "system", "content": "You are a creative fiction writer."},
        {"role": "user", "content": "What is the capital of France?"}
    ],
    temperature=0.9,
    max_tokens=300,
)

# Print output
print("\n--- RESPONSE ---\n")
print(response.choices[0].message.content)