import os
import uuid

from flask import Blueprint, render_template, session, request, flash, current_app, url_for, redirect

from DBConnection import get_db
from app.repositories.posts_repository import get_user_posts
from app.repositories.users_repository import get_user
from app.services.countries import check_country, COUNTRIES
from app.services.login_required import login_required
from app.services.allowed_images import allowed

users_bp = Blueprint("users", __name__)


@users_bp.route("/@<username>")
def profile(username):
    user = get_user(username)
    is_owner = session.get("user_id") == user["id"]
    user_posts = get_user_posts(username)
    return render_template("users/profile.html", user=user, is_owner=is_owner, user_posts=user_posts)


@users_bp.route("/edit_profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    user = get_user(session["username"])
    if request.method == "GET":
        return render_template("users/profile_edit.html",user=user,countries=COUNTRIES)

    bio = request.form.get("bio", "").strip() or None
    image = request.files.get("image")
    location = request.form.get("country", "").strip() or None
    if not check_country(location):
        flash("Unknown country")
        return render_template("users/profile_edit.html", user=user, countries=COUNTRIES)
    filename = None
    if image and image.filename:
        if not allowed(image):
            flash("Only jpg, png or jpeg")
            return render_template("users/profile_edit.html", user=user, countries=COUNTRIES)
        ext = image.filename.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        image.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))

    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO users_profile (user_id, bio, avatar_url, location)
                   VALUES (%s, %s, %s, %s) ON CONFLICT (user_id) DO
                UPDATE
                    SET bio = EXCLUDED.bio,
                    location = EXCLUDED.location,
                    avatar_url = COALESCE (EXCLUDED.avatar_url, users_profile.avatar_url)""",
                (session["user_id"], bio, filename, location),
            )

    return redirect(url_for("users.profile", username=session["username"]))

