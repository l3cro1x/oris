import os
import uuid

import psycopg
from flask import Blueprint, render_template, request, session, redirect, url_for, abort, flash, current_app
from werkzeug.utils import secure_filename

from DBConnection import get_db
from app.repositories.comments_repository import get_post_comments
from app.repositories.posts_repository import get_all_posts, get_post_by_id
from app.repositories.tags_repository import get_tag_id, get_posts_by_tag, get_post_tags
from app.services.allowed_images import allowed
from app.services.is_owner import is_owner
from app.services.login_required import login_required

posts_bp = Blueprint("posts", __name__)


@posts_bp.route("/community")
def community_page():
    posts = get_all_posts()
    return render_template("community/community.html", posts=posts)


@posts_bp.get("/posts/<int:post_id>")
def post_details(post_id):
    post = get_post_by_id(post_id)
    if post is None:
        abort(404)
    tags = get_post_tags(post_id)
    is_owner = session.get("user_id") == post.get("user_id")
    comments = get_post_comments(post_id)
    return render_template("community/post_details.html", post=post, comments=comments, is_owner=is_owner, tags=tags)


@posts_bp.route("/create_post", methods=["POST", "GET"])
@login_required
def create_post():
    if request.method == "GET":
        return render_template("community/post_create.html")
    else:
        title = request.form.get("title", type=str)
        description = request.form.get("body", type=str)
        tags = request.form.get("tags").strip()
        image = request.files.get("image")
        if not title:
            flash("No title or description")
            return render_template("community/post_create.html")
        if len(title) > 50:
            flash("Maximum length of title : 50 characters")
            return render_template("community/post_create.html")
        tags_array = []
        if tags:
            tags_array = [tag.strip().lower() for tag in set(tags.split(",")) if
                          tag.strip().lower() != "" and len(tag.strip().lower()) < 15]
            if len(tags_array) > 30:
                flash("Maximum amount of tags : 30")
                return render_template("community/post_create.html")

        filename = None
        if image and image.filename:
            if not allowed(image):
                flash("Only jpg,png or jpeg")
                return render_template("community/post_create.html")
            filename = f"{uuid.uuid4().hex}_{secure_filename(image.filename)}"
            image.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
        if filename is None:
            flash("No image")
            return render_template("community/post_create.html")
        try:
            with get_db() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("INSERT INTO posts (user_id,title,description) VALUES (%s,%s,%s) RETURNING id",
                                   (session["user_id"], title, description))
                    post_id = cursor.fetchone()['id']
                    if tags_array:
                        for tag in tags_array:
                            tag_id = get_tag_id(cursor, tag)
                            cursor.execute("INSERT INTO posts_tags (post_id,tag_id) VALUES (%s,%s)", (post_id, tag_id))
                    cursor.execute("INSERT INTO posts_images (post_id,image_url,position) VALUES (%s,%s,%s)",
                                   (post_id, filename, 1))
        except psycopg.Error:
            current_app.logger.exception("Database error")
            flash("Something went wrong")
            return render_template("community/post_create.html")

        return redirect(url_for("users.profile", username=session["username"]))


@posts_bp.route("/posts/<int:post_id>/edit_post", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    post = get_post_by_id(post_id)
    if post is None:
        abort(404)
    if not is_owner(post):
        abort(403)

    if request.method == "GET":
        return render_template("community/post_edit.html", post=post)
    else:
        title = request.form.get("title", "").strip()
        description = request.form.get("body", "").strip()
        image = request.files.get("image")

        if not title or not description:
            flash("Fill title and description")
            return render_template("community/post_edit.html", post=post), 400

        new_filename = None
        if image and image.filename:
            if not allowed(image):
                flash("Only png, jpg,jpeg")
                return render_template("community/post_edit.html", post=post), 400
            new_filename = f"{uuid.uuid4().hex}_{secure_filename(image.filename)}"
            image.save(os.path.join(current_app.config["UPLOAD_FOLDER"], new_filename))

        with get_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE posts SET title = %s, description = %s WHERE id = %s",
                    (title, description, post_id),
                )

                if new_filename:
                    cursor.execute(
                        "UPDATE posts_images SET image_url = %s WHERE post_id = %s AND position = 1",
                        (new_filename, post_id),
                    )
                    if cursor.rowcount == 0:
                        cursor.execute(
                            "INSERT INTO posts_images (post_id, image_url, position) VALUES (%s, %s, 1)",
                            (post_id, new_filename),
                        )
        old = post.get("image_url")
        if new_filename and old:
            try:
                os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], old))
            except OSError:
                pass
        print("ok")
        return redirect(url_for("posts.post_details", post_id=post_id))


@posts_bp.route("/posts/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    post = get_post_by_id(post_id)
    if post is None:
        abort(404)
    if not is_owner(post):
        abort(403)

    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM posts WHERE id = %s", (post_id,))

    if post.get("image_url"):
        try:
            os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], post["image_url"]))
        except OSError:
            pass

    return redirect(url_for("users.profile", username=session["username"]))


@posts_bp.get('/tag/<tag_name>')
def posts_by_tag(tag_name):
    posts = get_posts_by_tag(tag_name)
    return render_template('community/community.html', posts=posts)
