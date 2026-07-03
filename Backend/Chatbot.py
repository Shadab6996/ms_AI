from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import os

# Load environment variables
env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIkey = env_vars.get("GroqAPIkey")

client = Groq(api_key=GroqAPIkey)

# File to store chat logs
chatlog_path = r"Data/ChatLog.json"

# Ensure the chat log file exists
if not os.path.exists(chatlog_path) or os.path.getsize(chatlog_path) == 0:
    with open(chatlog_path, "w") as f:
        dump([], f)

# System role definition
System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""

SystemChatBot = [{"role": "system", "content": System}]


def RealtimeInformation():
    """Return formatted real-time information."""
    current_data_time = datetime.datetime.now()
    return (
        "Please use this real-time information if needed,\n"
        f"Day: {current_data_time.strftime('%A')}\n"
        f"Date: {current_data_time.strftime('%d')}\n"
        f"Month: {current_data_time.strftime('%B')}\n"
        f"Year: {current_data_time.strftime('%Y')}\n"
        f"Time: {current_data_time.strftime('%H')} hours :"
        f"{current_data_time.strftime('%M')} minutes :"
        f"{current_data_time.strftime('%S')} seconds.\n"
    )


def AnswerModifier(Answer: str) -> str:
    """Remove empty lines and clean up the answer."""
    lines = Answer.split("\n")
    non_empty_lines = [line.strip() for line in lines if line.strip()]
    return "\n".join(non_empty_lines)


def ChatBot(Query: str) -> str:
    """Send user query to chatbot and return response."""
    try:
        # Load previous messages
        with open(chatlog_path, "r") as f:
            messages = load(f)

        # Append user query
        messages.append({"role": "user", "content": Query})

        # Request completion from Groq API
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot
            + [{"role": "system", "content": RealtimeInformation()}]
            + messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
        )

        Answer = ""

        # Collect streamed response
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")

        # Append chatbot response
        messages.append({"role": "assistant", "content": Answer})

        # Save updated log
        with open(chatlog_path, "w") as f:
            dump(messages, f, indent=4)

        return AnswerModifier(Answer)

    except Exception as e:
        print(f"Error: {e}")
        return "Sorry, something went wrong. Please try again later."


# Main loop
if __name__ == "__main__":
    while True:
        user_input = input("Enter Your Question: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break
        print(ChatBot(user_input))
