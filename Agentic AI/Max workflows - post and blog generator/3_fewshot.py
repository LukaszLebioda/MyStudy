# X post generator with OpenAI SDK and with few-shot prompting see <examples> delimiters

# Few-shot prompting is a prompt engineering technique where you give an AI model a small number of input-output examples inside the prompt before asking it to complete a new task. The model uses these examples to recognize patterns, formatting, or tone without changing its underlying training weights.

# Zero-shot prompting: Gives instructions only, with no examples.
# One-shot prompting: Gives a single example alongside the task.
# Few-shot prompting: Typically 2 to 5 examples (sometimes more) to show the desired pattern.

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

        Here are some examples of topics and the corresponding posts you should generate:
        <examples>
            <example-1>
                <topic>
                Open LLMs are growing in popularity
                </topic>
                <post>
                Open LLMs are transforming the AI landscape. They allow developers to build innovative applications without being locked into proprietary systems. This openness fosters collaboration, transparency, and rapid advancement in AI research. #OpenAI #LLM
                </post>
            </example-1>
            <example-2>
                <topic>
                AI is changing the way we work
                </topic>
                <post>
                AI is changing the way we work. While some jobs may be automated, AI is also creating new opportunities, eg. AI-powered tools can handle repetitive tasks, allowing humans to focus on creative and strategic work. Embracing AI can lead to increased productivity and innovation in the workplace.
                </post>
            </example-2>
        </examples>

        Please use the tone, language, structure, and style of the examples provided above to generate a post that is engaging and relevant to the topic provided by the user.
        Don't use the content from the examples!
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