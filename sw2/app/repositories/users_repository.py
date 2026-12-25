from flask import abort

from DBConnection import get_db


def get_user(username):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """SELECT u.id, u.username, u.email,
                          p.avatar_url, p.bio, p.location
                   FROM users u
                   LEFT JOIN users_profile p ON p.user_id = u.id
                   WHERE u.username = %s""",
                (username,),
            )
            user = cursor.fetchone()
    if not user:
        abort(404)
    return user
