
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_wtf.csrf import CSRFProtect, generate_csrf

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from .env")

trusted_hosts = [
    "localhost",
    "127.0.0.1",
    "spectrixlabs.site",
    "www.spectrixlabs.site"
]

render_hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME")
if render_hostname:
    trusted_hosts.append(render_hostname)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "False").lower() == "true",
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
    TRUSTED_HOSTS=trusted_hosts,
)

csrf = CSRFProtect(app)

app.jinja_env.globals["csrf_token"] = generate_csrf

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/portfolio")
def portfolio():
    return render_template("portfolio.html")




@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not all([name, email, subject, message]):
            flash("Please complete all fields.", "error")
            return redirect(url_for("contact"))

        if (
            len(name) > 100
            or len(email) > 254
            or len(subject) > 150
            or len(message) > 5000
            or "\r" in email
            or "\n" in email
        ):
            flash("Please check your entries and try again.", "error")
            return redirect(url_for("contact"))

        api_key = os.getenv("RESEND_API_KEY")

        if not api_key:
            flash("Email service is not configured yet.", "error")
            return redirect(url_for("contact"))

        import json
        import urllib.request
        import urllib.error

        email_data = {
            "from": "Spectrix Labs <contact@mail.spectrixlabs.site>",
            "to": ["spectrixlabs@gmail.com"],
            "reply_to": email,
            "subject": f"Website Enquiry: {subject}",
            "text": (
                "New enquiry from the Spectrix Labs website.\n\n"
                f"Name: {name}\n"
                f"Email: {email}\n"
                f"Subject: {subject}\n\n"
                f"Message:\n{message}"
            )
        }

        try:
            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=json.dumps(email_data).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=20) as response:
                if response.status not in (200, 201):
                    raise RuntimeError("Resend email request failed.")

            flash(
                "Thank you! Your enquiry has been sent successfully.",
                "success"
            )

        except urllib.error.HTTPError as error:
            app.logger.error(
                "Resend API returned HTTP %s.", error.code
            )
            flash(
                "Sorry, we could not send your message. Please try WhatsApp.",
                "error"
            )

        except Exception:
            app.logger.exception("Contact form email delivery failed.")
            flash(
                "Sorry, we could not send your message. Please try WhatsApp.",
                "error"
            )

        return redirect(url_for("contact"))

    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=False)
