from flask import Flask

app = Flask(__name__)


@app.route("/")
def inicio():
    return """
        <h1>Contrapeso</h1>
        <h2>Distribuir com justiça. Crescer em conjunto.</h2>
        <p>Sistema de gestão sustentável do trabalho humano.</p>
    """


if __name__ == "__main__":
    app.run(debug=True, port=5050)