from flask import Flask
from db import init_db
from routes import register_routes

app = Flask(__name__)
app.secret_key = "dev-only-change-later"  # depois coloca a variavel do ambienet

init_db()
register_routes(app)


if __name__ == "__main__":
    app.run(debug=True)
