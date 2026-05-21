"""
main_routes.py
--------------
Blueprint for general pages: Home, About, Developer Profile, Contact.
"""

from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@main_bp.route("/home")
def index():
    return render_template("index.html", title="Smart Healthcare Management System")


@main_bp.route("/about")
def about():
    return render_template("about.html", title="About")


@main_bp.route("/developer")
def developer():
    return render_template("developer.html", title="Developer Profile")


@main_bp.route("/contact")
def contact():
    return render_template("contact.html", title="Contact Us")
