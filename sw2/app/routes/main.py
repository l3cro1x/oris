from flask import render_template, Blueprint

from app.repositories.posts_repository import get_first_six_posts

main_bp = Blueprint('main',__name__)
@main_bp.route('/')
def home():
    posts = get_first_six_posts()
    return render_template("base/main.html",posts = posts)
@main_bp.route('/about')
def about():
    return render_template("base/about.html")
