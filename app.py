import bcrypt
from click import password_option
from flask import Flask, render_template, request, session, url_for, redirect
from db import init_db, get_user_by_email

app = Flask(__name__)
app.secret_key = "dev-only-change-later"  # depois coloca a variavel do ambienet

init_db()


@app.route("/")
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
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
