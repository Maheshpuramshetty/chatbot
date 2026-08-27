"""
console_chat.py

Console interface for Nova chatbot.
"""

from chatbot_engine import get_response, BOT_NAME


def main():

    session = {
        "name": None,
        "history": [],
        "session_id": "console"
    }

    print("=" * 55)
    print(
        f"  {BOT_NAME} Chatbot - "
        "type 'help' for help and 'bye' to exit"
    )
    print("=" * 55)

    print()
    print(
        f"{BOT_NAME}: Hello! What's your name?"
    )
    print()

    while True:

        try:

            user_input = input("You: ").strip()

        except (EOFError, KeyboardInterrupt):

            print()
            print(
                f"{BOT_NAME}: Goodbye! Chat log saved."
            )
            break

        if not user_input:
            continue

        reply, intent = get_response(
            user_input,
            session
        )

        print(f"{BOT_NAME}: {reply}")
        print()

        if intent == "goodbye":
            break

    print(
        "Conversation saved to chat_log.txt "
        "and chat_log.json"
    )


if __name__ == "__main__":
    main()