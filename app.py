from flask import Flask, render_template

app = Flask(__name__)
app.secret_key = "dev-only-change-later" # depois coloca a variavel do ambienet

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
