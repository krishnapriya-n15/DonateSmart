import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from rag import retrieve_context

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("API key not found. Check your .env file.")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)


def ask_ai(question):

    # Retrieve relevant information using RAG
    context = retrieve_context(question)

    prompt = f"""
    You are Donate Smart AI Assistant.

    Answer the user's question using only the
    donation centre information provided below.

    Retrieved Information:
    {context}

    If the information is unavailable,
    clearly say that it is not available.

    User Question:
    {question}
    """

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content
if __name__ == "__main__":
    print("Donate Smart AI Assistant")

    question = input("Ask your question: ")

    answer = ask_ai(question)

    print("\nAI Response:")
    print(answer)

