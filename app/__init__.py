
import os
import sqlite3

from flask import Flask, abort, redirect, render_template, request, url_for

from .database import init_app as init_database
from .plant_store import create_plant, get_plant, list_plants


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(DATABASE=os.path.join(app.instance_path, "nursery.db"))
    if test_config is not None:
        app.config.update(test_config)

    init_database(app)

    # T02 provides navigation only; these routes are intentionally unprotected.
    @app.route("/")
    def login():
        return render_template("index.html")

    @app.route("/home")
    def home():
        return render_template("home.html")

    @app.route("/plants")
    def my_plants():
        return render_template("my_plants.html", plants=list_plants())

    @app.route("/assistant")
    def assistant():
        return render_template("assistant.html")

    @app.route("/plants/add", methods=["GET", "POST"])
    def add_plant():
        if request.method == "POST":
            name = request.form.get("name", "")
            notes = request.form.get("notes", "").strip() or None
            try:
                plant = create_plant(name, notes=notes)
            except ValueError:
                return render_template(
                    "add_plant.html",
                    error="يرجى إدخال اسم النبتة.",
                    name_value=name,
                    notes_value=request.form.get("notes", ""),
                ), 400
            except sqlite3.Error:
                return render_template(
                    "add_plant.html",
                    error="تعذر حفظ النبتة. يرجى المحاولة مرة أخرى.",
                    name_value=name,
                    notes_value=request.form.get("notes", ""),
                ), 500
            return redirect(
                url_for("plant_details", plant_id=plant["id"], created=1)
            )

        return render_template("add_plant.html", name_value="", notes_value="")

    @app.route("/plants/<int:plant_id>")
    def plant_details(plant_id):
        plant = get_plant(plant_id)
        if plant is None:
            abort(404)
        return render_template(
            "plant_details.html",
            plant=plant,
            plant_created=request.args.get("created") == "1",
        )

    @app.route("/plants/<int:plant_id>/inspection")
    def plant_inspection(plant_id):
        plant = get_plant(plant_id)
        if plant is None:
            abort(404)
        return render_template("inspection.html", plant=plant)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    return app
