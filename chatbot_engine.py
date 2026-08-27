import re
import random
import json
import os
from datetime import datetime


BOT_NAME = "Nova"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(BASE_DIR, "chat_log.txt")
LOG_JSON = os.path.join(BASE_DIR, "chat_log.json")


KNOWLEDGE_BASE = {
    "machine learning":
        "Machine learning is a branch of AI where computers learn patterns from data instead of being explicitly programmed.",

    "graph database":
        "A graph database stores data as nodes and relationships, making it fast to query how things connect.",

    "python":
        "Python is a high-level, easy-to-read programming language. It is widely used for web development, automation, data science, and AI.",

    "chatbot":
        "A chatbot is a computer program that simulates conversation with users.",

    "flask":
        "Flask is a lightweight Python web framework used to build web applications and APIs.",

    "html":
        "HTML stands for HyperText Markup Language. It is used to structure content on web pages.",

    "css":
        "CSS stands for Cascading Style Sheets. It is used to style HTML web pages.",

    "ai":
        "AI stands for Artificial Intelligence. It is the field of building machines that can perform tasks that normally require human intelligence."
}


JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the developer go broke? Because they used up all their cache.",
    "I would tell you a UDP joke, but you might not get it.",
    "There are only 10 types of people: those who understand binary and those who don't.",
    "Why do Python programmers wear glasses? Because they can't C."
]


FUN_FACTS = [
    "The first computer bug was an actual moth stuck in a relay in 1947.",
    "Python was named after Monty Python, not the snake.",
    "The first chatbot, ELIZA, was created in 1966.",
    "The @ symbol was first used in email addresses in 1971.",
    "The first website was created at CERN."
]


DEFAULT_RESPONSES = [
    "I don't have an answer for that yet. Try 'help' to see what I can do.",
    "I'm not sure I understood that. Could you rephrase it?",
    "Ask me about Python, AI, Flask, HTML, CSS, or say 'joke'."
]


def greeting_response(name, match):
    hour = datetime.now().hour

    if hour < 12:
        greeting = "Good morning"
    elif hour < 18:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    if name:
        return f"{greeting}, {name}! I'm {BOT_NAME}. How can I help you today?"

    return f"{greeting}! I'm {BOT_NAME}. How can I help you today?"


def name_set_response(name, match):
    return f"Nice to meet you, {name}! I'll remember that."


def name_ask_response(name, match):
    return f"I'm {BOT_NAME}, your friendly rule-based chatbot!"


def how_are_you_response(name, match):
    return "I'm just a program, but I'm running smoothly! How about you?"


def thanks_response(name, match):
    return random.choice([
        "You're welcome!",
        "Anytime!",
        "Glad I could help!"
    ])


def help_response(name, match):

    topics = ", ".join(sorted(KNOWLEDGE_BASE.keys()))

    return (
        "Here's what I can do:\n"
        "- Say hello\n"
        "- Remember your name\n"
        "- Tell jokes\n"
        "- Tell fun facts\n"
        "- Answer questions about: "
        + topics +
        "\n"
        "- Say 'bye' to exit"
    )


def joke_response(name, match):
    return random.choice(JOKES)


def fun_fact_response(name, match):
    return "Did you know? " + random.choice(FUN_FACTS)


def goodbye_response(name, match):

    if name:
        return f"Goodbye, {name}! Thanks for chatting with {BOT_NAME}."

    return f"Goodbye! Thanks for chatting with {BOT_NAME}."


INTENTS = [

    {
        "name": "goodbye",
        "patterns": [
            r"\bbye\b",
            r"\bgoodbye\b",
            r"\bsee you\b",
            r"\bexit\b",
            r"\bquit\b"
        ],
        "response": goodbye_response
    },

    {
        "name": "name_set",
        "patterns": [
            r"\bmy name is ([a-zA-Z]+)",
            r"\bi am ([a-zA-Z]+)",
            r"\bcall me ([a-zA-Z]+)"
        ],
        "response": name_set_response,
        "captures_name": True
    },

    {
        "name": "greeting",
        "patterns": [
            r"\bhi\b",
            r"\bhello\b",
            r"\bhey\b",
            r"\bgood morning\b",
            r"\bgood afternoon\b",
            r"\bgood evening\b"
        ],
        "response": greeting_response
    },

    {
        "name": "name_ask",
        "patterns": [
            r"what'?s your name",
            r"who are you"
        ],
        "response": name_ask_response
    },

    {
        "name": "how_are_you",
        "patterns": [
            r"how are you",
            r"how'?s it going",
            r"how you doing"
        ],
        "response": how_are_you_response
    },

    {
        "name": "thanks",
        "patterns": [
            r"\bthanks\b",
            r"\bthank you\b"
        ],
        "response": thanks_response
    },

    {
        "name": "help",
        "patterns": [
            r"\bhelp\b",
            r"what can you do"
        ],
        "response": help_response
    },

    {
        "name": "joke",
        "patterns": [
            r"\bjoke\b",
            r"make me laugh"
        ],
        "response": joke_response
    },

    {
        "name": "fun_fact",
        "patterns": [
            r"fun fact",
            r"tell me something"
        ],
        "response": fun_fact_response
    }
]


def match_knowledge_base(message):

    for keyword, answer in KNOWLEDGE_BASE.items():

        if keyword in message:
            return answer

    return None


def get_response(message, session):

    text = message.strip()

    if not text:
        return "", "empty"

    lowered = text.lower()

    # Check intents
    for intent in INTENTS:

        for pattern in intent["patterns"]:

            match = re.search(pattern, lowered)

            if match:

                if intent.get("captures_name"):

                    if match.groups():

                        session["name"] = (
                            match.group(1).capitalize()
                        )

                reply = intent["response"](
                    session.get("name"),
                    match
                )

                log_turn(
                    session,
                    text,
                    reply,
                    intent["name"]
                )

                return reply, intent["name"]

    # Check knowledge base
    answer = match_knowledge_base(lowered)

    if answer:

        log_turn(
            session,
            text,
            answer,
            "knowledge_base"
        )

        return answer, "knowledge_base"

    # Fallback
    reply = random.choice(DEFAULT_RESPONSES)

    log_turn(
        session,
        text,
        reply,
        "fallback"
    )

    return reply, "fallback"


def log_turn(
    session,
    user_message,
    bot_response,
    intent_name
):

    entry = {
        "timestamp":
            datetime.now().isoformat(
                timespec="seconds"
            ),

        "session_id":
            session.get(
                "session_id",
                "web"
            ),

        "user":
            user_message,

        "bot":
            bot_response,

        "intent":
            intent_name
    }

    session.setdefault(
        "history",
        []
    ).append(entry)

    # Save TXT log
    try:

        with open(
            LOG_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                f"[{entry['timestamp']}] "
                f"USER: {user_message}\n"
            )

            file.write(
                f"[{entry['timestamp']}] "
                f"{BOT_NAME}: {bot_response}\n"
            )

    except OSError as error:

        print(
            f"Log warning: {error}"
        )

    # Read JSON log
    logs = []

    if os.path.exists(LOG_JSON):

        try:

            with open(
                LOG_JSON,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

                if isinstance(data, list):
                    logs = data

        except (
            json.JSONDecodeError,
            OSError
        ):

            logs = []

    logs.append(entry)

    # Save JSON
    try:

        with open(
            LOG_JSON,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                logs,
                file,
                indent=2,
                ensure_ascii=False
            )

    except OSError as error:

        print(
            f"JSON log warning: {error}"
        )