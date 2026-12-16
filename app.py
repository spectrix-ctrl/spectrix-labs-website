
import os
import smtplib

from email.message import EmailMessage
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

        mail_username = os.getenv("MAIL_USERNAME")
        mail_password = os.getenv("MAIL_PASSWORD")

        if not mail_username or not mail_password:
            flash("Email service is not configured yet.", "error")
            return redirect(url_for("contact"))

        msg = EmailMessage()
        msg["Subject"] = f"Website Enquiry: {subject}"
        msg["From"] = mail_username
        msg["To"] = mail_username
        msg["Reply-To"] = email

        msg.set_content(
            f"""
New enquiry from the Spectrix Labs website.

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
"""
        )

        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
                server.starttls()
                server.login(mail_username, mail_password)
                server.send_message(msg)

            flash("Thank you! Your enquiry has been sent successfully.", "success")

        except Exception:
            app.logger.exception("Contact form email delivery failed.")
            flash("Sorry, we could not send your message. Please try WhatsApp.", "error")

        return redirect(url_for("contact"))

    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=False)
