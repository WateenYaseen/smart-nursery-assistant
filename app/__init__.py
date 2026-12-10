
from flask import Flask, render_template


def create_app():
    app = Flask(__name__)

    # T02 provides navigation only; these routes are intentionally unprotected.
    @app.route("/")
    def login():
        return render_template("index.html")

    @app.route("/home")
    def home():
        return render_template("home.html")

    @app.route("/plants")
    def my_plants():
        return render_template("my_plants.html")

    @app.route("/assistant")
    def assistant():
        return render_template("assistant.html")

    @app.route("/plants/add")
    def add_plant():
        return render_template("add_plant.html")

    @app.route("/plants/<int:plant_id>")
    def plant_details(plant_id):
        return render_template("plant_details.html", plant_id=plant_id)

    @app.route("/plants/<int:plant_id>/inspection")
    def plant_inspection(plant_id):
        return render_template("inspection.html", plant_id=plant_id)

    return app
