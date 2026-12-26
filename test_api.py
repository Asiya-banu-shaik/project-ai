from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

try:
    response = client.responses.create(
        model="gpt-6.2-astra",
        input="Generate one HTML quiz question."
    )

    print(response.output_text)

except Exception as e:
    print("API ERROR:", repr(e))