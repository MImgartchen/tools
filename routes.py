import bcrypt
from flask import render_template, request, session, url_for, redirect
from db import (
    get_user_by_email,
    get_user_by_id,
    update_user_password,
    update_user_profile,
)
from auth import admin_required, login_required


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

    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        user_id = session["user_id"]
        message = ""

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            lastname = request.form.get("lastname", "").strip()
            password = request.form.get("password", "")
            password2 = request.form.get("password2", "")

            if name and lastname:
                update_user_profile(user_id, name, lastname)
                message = "Profil wurde aktualisiert."
            else:
                message = "Vorname und Nachname dürfen nicht leer sein."

            if password or password2:
                if len(password) < 12:
                    message = "Passwort muss mindestens 12 Zeichen haben."
                elif password != password2:
                    message = "Passwörter stimmen nicht überein."
                else:
                    update_user_password(user_id, password)
                    message = "Passwörter wurde aktualisert."

        user = get_user_by_id(session["user_id"])
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return render_template("profile.html", user=user, message=message)

    @app.route("/admin", methods=["GET", "POST"])
    @login_required
    @admin_required
    def admin():
        return render_template("admin.html")
