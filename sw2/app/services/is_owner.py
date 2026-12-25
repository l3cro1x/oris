from flask import session


def is_owner(post):
    return session.get("user_id") is not None and post.get("user_id") == session.get("user_id")


