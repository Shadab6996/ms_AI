import cohere
from rich import print
from dotenv import dotenv_values

# 1. Load environment variables
env_vars = dotenv_values(".env")
cohere_api_key = env_vars.get("cohereAPIkey")

# Ensure API key is present
if not cohere_api_key:
    raise ValueError("CohereAPIkey not found in .env file")

# 2. Initialize Cohere client
co = cohere.Client(api_key=cohere_api_key)

# 3. Supported functions list
funcs = [
    "exit", "general", "realtime", "open", "close", "play",
    "generate image", "system", "content", "google search",
    "youtube search", "reminder"
]

# 4. Initial chat history
ChatHistory = [
    {"role": "USER", "message": "How are you?"},
    {"role": "CHATBOT", "message": "general How are you?"},
    {"role": "USER", "message": "Do you like pizza?"},
    {"role": "CHATBOT", "message": "general Do you like pizza?"},
    {"role": "USER", "message": "open chrome and tell me about Mahatma Gandhi"},
    {"role": "CHATBOT", "message": "open chrome, general tell me about Mahatma Gandhi"},
    {"role": "USER", "message": "open chrome and open firefox"},
    {"role": "CHATBOT", "message": "open chrome, open firefox"},
    {"role": "USER", "message": "what is todays date and by the way remind me i have dance performence on 5 aug 11am"},
    {"role": "CHATBOT", "message": "general what is todays date , reminder dance performance 5 aug 11am"},
    {"role": "USER", "message": "chat with me"},
    {"role": "CHATBOT", "message": "general chat with me"}
]

# 5. Preamble that guides model behavior
preamble = """
You are a very accurate Decision-Making Model, which decides what kind of a query is given to you.
You will decide whether a query is a 'general' query, a 'realtime' query, or is asking to perform any task or automation like 'open facebook, instagram', 'can you write an application and open it in notepad'
*** Do not answer any query, just decide what kind of query is given to you. ***
-> Respond with 'general ( query )' if it's something a normal chatbot can answer.
-> Respond with 'realtime ( query )' if it requires up-to-date info like news or people.
-> Respond with 'open (app name)', 'close (app name)', etc. if the user requests an action.
-> If user says 'bye', reply with 'exit'.
-> If confused, default to 'general (query)'.
"""

# 6. Main decision-making function
def FirstLayerDMM(prompt: str = "test"):
    ChatHistory.append({"role": "USER", "message": prompt})

    stream = co.chat_stream(
        model="command-r-plus",
        message=prompt,
        preamble=preamble,
        chat_history=ChatHistory,
        temperature=0.7,
        connectors=[],
        prompt_truncation="OFF"
    )

    response_text = ""
    for event in stream:
        if event.event_type == "text-generation":
            response_text += event.text

    # Clean and extract tasks
    response_text = response_text.replace("\n", "")
    tasks = [t.strip() for t in response_text.split(",")]

    detected = []
    for task in tasks:
        for func in funcs:
            if task.lower().startswith(func):
                detected.append(task)

    # Re-ask if uncertain
    if any("(query)" in t for t in detected):
        return FirstLayerDMM(prompt=prompt)
    return detected

# 7. Command-line interface
if __name__ == "__main__":
    print("[bold cyan]Cohere Decision Model[/bold cyan]")
    while True:
        user_input = input(">>> ")
        if user_input.strip().lower() in ["exit", "quit"]:
            print("[bold red]Goodbye.[/bold red]")
            break
        result = FirstLayerDMM(user_input)
        print("[bold green]Result:[/bold green]", result)
