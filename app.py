import os
import secrets

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from chatbot_engine import (
    get_response,
    BOT_NAME
)


# --------------------------------------------------
# Flask configuration
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

TEMPLATE_DIR = os.path.join(
    BASE_DIR,
    "templates"
)

STATIC_DIR = os.path.join(
    BASE_DIR,
    "static"
)


app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR
)


app.secret_key = os.environ.get(
    "CHATBOT_SECRET_KEY",
    secrets.token_hex(32)
)


# --------------------------------------------------
# Home page
# --------------------------------------------------

@app.route("/")
def index():

    history = session.get(
        "history",
        []
    )

    return render_template(
        "chat.html",
        history=history,
        bot_name=BOT_NAME
    )


# --------------------------------------------------
# Send message
# --------------------------------------------------

@app.route(
    "/send",
    methods=["POST"]
)
def send():

    message = request.form.get(
        "message",
        ""
    ).strip()

    if message:

        if "session_id" not in session:

            session["session_id"] = (
                secrets.token_hex(8)
            )

        chatbot_session = {

            "name":
                session.get("name"),

            "history":
                session.get(
                    "history",
                    []
                ),

            "session_id":
                session.get(
                    "session_id"
                )
        }

        get_response(
            message,
            chatbot_session
        )

        session["name"] = (
            chatbot_session.get("name")
        )

        session["history"] = (
            chatbot_session.get(
                "history",
                []
            )
        )

        session["session_id"] = (
            chatbot_session.get(
                "session_id"
            )
        )

        session.modified = True

    return redirect(
        url_for("index")
    )


# --------------------------------------------------
# Clear conversation
# --------------------------------------------------

@app.route(
    "/reset",
    methods=["POST"]
)
def reset():

    session.clear()

    return redirect(
        url_for("index")
    )


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.route("/health")
def health():

    return "NOVA CHATBOT IS WORKING CORRECTLY!"


# --------------------------------------------------
# Start application
# --------------------------------------------------

if __name__ == "__main__":

    print()
    print("=" * 60)
    print("             NOVA RULE-BASED CHATBOT")
    print("=" * 60)
    print()
    print("Application:")
    print("http://127.0.0.1:5000")
    print()
    print("Health Check:")
    print("http://127.0.0.1:5000/health")
    print()
    print("Press CTRL+C to stop the server.")
    print()
    print("=" * 60)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )