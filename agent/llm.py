import os

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

def call_llm(messages):

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
        temperature=0.2
    )

    return response.choices[0].message.content