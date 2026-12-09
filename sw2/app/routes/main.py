from flask import render_template, Blueprint

main_bp = Blueprint('main',__name__)
@main_bp.route('/')
def main():
    return render_template("base/base.html")
@main_bp.route('/about')
def about():
    return render_template("base/about.html")
