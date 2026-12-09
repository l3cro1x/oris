from flask import Blueprint, render_template

community_bp = Blueprint("community",__name__)

@community_bp.route("/community")
def community_page():
    return render_template("community/community.html")