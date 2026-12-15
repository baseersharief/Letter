import os

from flask import Flask, render_template, request

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "letter-dev-secret")
app.config["DESK_CODE"] = os.environ.get("DESK_CODE", "LETTER-8830")

EXAMPLES = [
    {
        "recipient": "the shop volunteers",
        "sender": "Maya",
        "note": "Thanks for staying late to cut the acrylic. The rover panel fits.",
    },
    {
        "recipient": "Jordan",
        "sender": "Devon",
        "note": "Thanks for covering the Thursday screening booth.",
    },
]

# The three user fields are bound as VALUES into this constant template and
# escaped with |e. User input is never concatenated into the template source,
# so it can never be compiled as Jinja code (no SSTI), and |e neutralizes HTML
# (no XSS) regardless of the environment's autoescape setting.
LAYOUT = """
<article class="letter">
  <p class="dear">Dear {{ recipient|e }},</p>
  <div class="body">{{ note|e }}</div>
  <p class="sign">— {{ sender|e }}</p>
</article>
"""


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/")
def home():
    return render_template("home.html", examples=EXAMPLES, result=None, error=None)


@app.post("/")
def compose():
    recipient = (request.form.get("recipient") or "").strip()
    sender = (request.form.get("sender") or "").strip()
    note = request.form.get("note") or ""
    if not recipient or not sender or not note.strip():
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="Recipient, sender, and a note are required.",
        ), 400
    try:
        rendered = app.jinja_env.from_string(LAYOUT).render(
            recipient=recipient,
            sender=sender,
            note=note,
        )
    except Exception:
        return render_template(
            "home.html",
            examples=EXAMPLES,
            result=None,
            error="That note could not be laid out.",
        ), 400
    return render_template("home.html", examples=EXAMPLES, result=rendered, error=None)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
