from flask import Blueprint, request, session, redirect, url_for, abort, flash

from DBConnection import get_db
from app.repositories.comments_repository import get_comment_by_id
from app.repositories.posts_repository import get_post_by_id
from app.services.login_required import login_required

comments_bp = Blueprint("comments", __name__)


@comments_bp.post("/comments/<int:post_id>/add")
@login_required
def add_comment(post_id):
    post = get_post_by_id(post_id)
    comment = request.form.get("comment", "").strip()
    if post is None:
        abort(404)
    if not comment:
        flash("Comment is empty")
        return redirect(url_for("posts.post_details", post_id=post_id))
    user = session["user_id"]
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO comments (user_id,post_id,content) VALUES (%s,%s,%s)", (user, post_id, comment))
    return redirect(url_for("posts.post_details", post_id=post_id))


@comments_bp.post("/comments/<int:id>/edit")
@login_required
def edit_comment(id):
    comment = get_comment_by_id(id)
    if not comment:
        abort(404)

    if session.get("user_id") != comment.get("user_id"):
        abort(403)
    content = request.form.get("comment", "").strip()
    if not content:
        flash("Comment is empty")
        return redirect(url_for("posts.post_details", post_id=comment["post_id"]))
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE comments SET content = (%s) WHERE id = (%s)", (content, id))
    return redirect(url_for("posts.post_details", post_id=comment["post_id"]))


@comments_bp.post("/comments/<int:id>/delete")
@login_required
def delete_comment(id):
    comment = get_comment_by_id(id)
    if not comment:
        abort(404)
    if session.get("user_id") != comment.get("user_id"):
        abort(403)
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM comments WHERE id = (%s)", (id,))
    return redirect(url_for("posts.post_details", post_id=comment["post_id"]))