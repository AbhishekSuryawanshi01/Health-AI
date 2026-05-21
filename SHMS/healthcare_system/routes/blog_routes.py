"""
blog_routes.py
--------------
Blueprint for the health-education blog section.
In production, blog posts would be fetched from a database.
This module provides static demo posts.
"""

from flask import Blueprint, abort, render_template

blog_bp = Blueprint("blog", __name__)

# ── Static blog posts (replace with DB queries in production) ─────────────────
BLOG_POSTS = [
    {
        "id": 1,
        "title": "Understanding Your Immune System",
        "category": "Wellness",
        "summary": "Learn how your body's defence mechanisms work and how to keep them strong.",
        "content": "Your immune system is a complex network of cells, tissues, and organs ...",
        "author": "Dr. Health Bot",
        "date": "2024-05-10",
        "image": "immune_system.jpg",
        "read_time": 5,
    },
    {
        "id": 2,
        "title": "Top 10 Early Warning Signs You Shouldn't Ignore",
        "category": "Prevention",
        "summary": "Recognising subtle symptoms early can make all the difference.",
        "content": "Many serious conditions begin with mild, easy-to-dismiss symptoms ...",
        "author": "Dr. Health Bot",
        "date": "2024-05-15",
        "image": "warning_signs.jpg",
        "read_time": 7,
    },
    {
        "id": 3,
        "title": "The Science Behind a Balanced Diet",
        "category": "Nutrition",
        "summary": "Explore how macronutrients and micronutrients fuel every system in your body.",
        "content": "A balanced diet supplies the energy and nutrients your body needs ...",
        "author": "Dr. Health Bot",
        "date": "2024-05-20",
        "image": "balanced_diet.jpg",
        "read_time": 6,
    },
]


@blog_bp.route("/")
def blog_list():
    return render_template("blog_list.html", title="Health Blog", posts=BLOG_POSTS)


@blog_bp.route("/<int:post_id>")
def blog_detail(post_id: int):
    post = next((p for p in BLOG_POSTS if p["id"] == post_id), None)
    if post is None:
        abort(404)
    return render_template("blog_detail.html", title=post["title"], post=post)
