
from flask import Flask, render_template


def create_app():
    app = Flask(__name__)

    @app.route("/")
    def login():
        return render_template("index.html")

    @app.route("/home")
    def home():
        return render_template("home.html")

    return app
