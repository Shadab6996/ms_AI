import datetime
import os
from json import load, dump
import sqlite3  # Optional for future storage
from dotenv import load_dotenv
from groq import Groq  # Make sure `pip install groq duckduckgo-search`
from ddgs import DDGS


# ---------------- Load environment variables ----------------
load_dotenv(".env")

Username = os.getenv("Username", "User")
AssistantName = os.getenv("AssistantName", "Assistant")
GrogAPIkey = os.getenv("GroqAPIkey")

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {AssistantName} which has real-time up-to-date information from the internet.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.***
*** Just answer the question from the provided data in a professional way. ***"""

# ---------------- Initialize Groq Client ----------------
client = Groq(api_key=GrogAPIkey)

# ---------------- Load or create chat log ----------------
if not os.path.exists("Data"):
    os.makedirs("Data")

try:
    with open("Data/ChatLog.json", "r") as f:
        messages = load(f)
except FileNotFoundError:
    with open("Data/ChatLog.json", "w") as f:
        dump([], f)
    messages = []

# ---------------- Search using DuckDuckGo ----------------
def WebSearch(query, max_results=5):
    Answer = f"The search results for '{query}' are:\n\n[start]\n"
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=max_results)
        for r in results:
            Answer += f"Title: {r['title']}\nDescription: {r['body']}\n\n"
    Answer += "[end]"
    return Answer

# ---------------- Answer Cleaner ----------------
def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

# ---------------- System Chatbot Base ----------------
SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello, how can I help you?"}
]

# ---------------- Real-time Information ----------------
def Information():
    now = datetime.datetime.now()
    return (
        "Use This Real-time Information if needed:\n"
        f"Day: {now.strftime('%A')}\n"
        f"Date: {now.strftime('%d')}\n"
        f"Month: {now.strftime('%B')}\n"
        f"Year: {now.strftime('%Y')}\n"
        f"Time: {now.strftime('%H')} hours, {now.strftime('%M')} minutes, {now.strftime('%S')} seconds.\n"
    )

# ---------------- Chatbot Core ----------------
def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    # Load previous chat log
    with open("Data/ChatLog.json", "r") as f:
        messages = load(f)

    messages.append({"role": "user", "content": f"{prompt}"})

    # Add Web Search results
    SystemChatBot.append({"role": "system", "content": WebSearch(prompt)})

    # Generate response with Groq
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=SystemChatBot + [{"role": "system", "content": Information()}] + messages,
        temperature=0.7,
        max_tokens=2048,
        top_p=1,
        stream=True
    )

    Answer = ""
    for chunk in completion:
        if chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    Answer = Answer.strip().replace("</s>", "")
    messages.append({"role": "assistant", "content": Answer})

    # Save updated log
    with open("Data/ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    # Remove extra system message
    SystemChatBot.pop()

    return AnswerModifier(Answer)

# ---------------- Interactive Mode ----------------
if __name__ == "__main__":
    while True:
        prompt = input("Enter your query: ")

        if prompt.lower() in ["exit", "quit", "bye"]:
            print("Goodbye! 👋")
            break

        print("\n" + RealtimeSearchEngine(prompt) + "\n")
