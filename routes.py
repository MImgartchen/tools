import bcrypt
from flask import render_template, request, session, url_for, redirect
from db import get_user_by_email
from auth import login_required


def register_routes(app):
    @app.route("/")
    @login_required
    def home():

        if not session.get("user_id"):
            return redirect(url_for("login"))
        return render_template("home.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = ""

        if request.method == "POST":
            email = request.form.get("email", "").strip()
            password = request.form.get("password", "").strip()

            user = get_user_by_email(email)

            if user is None or user["active"] != 1:
                error = "E-Mail und/oder Passwort sind falsch."

            elif not bcrypt.checkpw(
                password.encode("utf-8"),
                user["password_hash"].encode("utf-8"),
            ):
                error = "E-Mail und/oder Passwort sind Falsch."

            else:
                session["user_id"] = user["id"]
                session["email"] = user["email"]
                session["role"] = user["role"]
                return redirect(url_for("home"))

        return render_template("login.html", error=error)

    @app.route("/logout")
    @login_required
    def logout():
        session.pop("user_id", None)
        return redirect(url_for("login"))

    @app.route("/profile")
    @login_required
    def profile():
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return render_template("profile.html")
