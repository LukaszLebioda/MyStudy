# X post generator with raw code

# WORKFLOW
# it's not a versatile chat application (like chat GPT)
# it's a simple workflow that allows to create a post on X
# workflow performs single tasks with or without AI support

# to run the workflow:
# python3 main.py
# uv run main.py

import os

# uv sync -> installs required packages from pyproject.toml
# uv add requests + uv add python-dotenv -> does the same, but one by one
import requests
from dotenv import load_dotenv
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

 # creates a prompt that accepts user input (topic)
 # (e.g. user input: "How to make a viral post on X about AI")
def generate_x_post(topic: str) -> str:
    prompt = f"""
        You are an expert social media manager, and you excel at crafting viral and highly engaging posts for X (formerly Twitter).

        Your task is to generate a post that is concise, impactful, and tailored to the topic provided by the user.
        Avoid using hashtags and lots of emojis (a few emojis are okay, but not too many).

        Keep the post short and focused, structure it in a clean, readable way, using line breaks and empty lines to enhance readability.

        Here's the topic provided by the user for which you need to generate a post:
        <topic>
        {topic}
        </topic>
"""
    # send the prompt to the AI API
    payload = {"model": "gpt-4o", "input": prompt}
    response = requests.post(
        "https://api.openai.com/v1/responses",
        json=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}",
        },
    )

    # extracts the response from the AI API  
    # AI API may be array of objects, so we need to navigate through the structure to get the text content
    response_text = (
        response.json().get("output", [{}])[0].get("content", [{}])[0].get("text", "")
    )
    return response_text

# main function that runs the whole workflow
# (asks user for input, generates a post, and prints it)
def main():
    usr_input = input("What should the post be about? ")
    x_post = generate_x_post(usr_input)
    print("Generated X post")
    print(x_post)


if __name__ == "__main__":
    main()