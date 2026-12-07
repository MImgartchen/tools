from flask import Flask, render_template
from db import init_db

app = Flask(__name__)
app.secret_key = "dev-only-change-later"  # depois coloca a variavel do ambienet

init_db()


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
