# X post generator with OpenAI SDK

# to run the workflow:
# python3 main.py
# uv run main.py

import os

from openai import OpenAI

# uv sync -> installs required packages from pyproject.toml
from dotenv import load_dotenv
load_dotenv()

client = OpenAI()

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
    response = client.realtime.responses.create(
        model="gpt-4o",
        input=prompt,
    )

    # returns the response from the AI API  
    return response.output_text

# main function that runs the whole workflow
# (asks user for input, generates a post, and prints it)
def main():
    usr_input = input("What should the post be about? ")
    x_post = generate_x_post(usr_input)
    print("Generated X post")
    print(x_post)


if __name__ == "__main__":
    main()