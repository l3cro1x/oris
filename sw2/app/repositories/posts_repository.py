from DBConnection import get_db
from app.repositories.users_repository import get_user

def get_user_posts(username):
    user_id = get_user(username)["id"]
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""SELECT p.id, p.title, p.description, p.created_at, u.username, pi.image_url, up.avatar_url
                              FROM posts p
                                       JOIN users u ON p.user_id = u.id
                                       LEFT JOIN posts_images pi ON pi.post_id = p.id
                                       LEFT JOIN users_profile up on u.id = up.user_id
                              WHERE p.user_id = (%s)
                              ORDER BY p.id DESC""",(user_id,))
            posts = cursor.fetchall()
            return posts
def get_all_posts():
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""SELECT p.id, p.title, p.description, p.created_at, u.username, pi.image_url, up.avatar_url
                              FROM posts p
                                       JOIN users u ON p.user_id = u.id
                                       LEFT JOIN posts_images pi ON pi.post_id = p.id
                                       LEFT JOIN users_profile up on u.id = up.user_id
                              ORDER BY p.id DESC""")
            posts = cursor.fetchall()
            return posts
def get_first_six_posts():
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""SELECT p.id, p.title, p.description, p.created_at, u.username, pi.image_url, up.avatar_url
                              FROM posts p
                                       JOIN users u ON p.user_id = u.id
                                       LEFT JOIN posts_images pi ON pi.post_id = p.id
                                       LEFT JOIN users_profile up on u.id = up.user_id

                              ORDER BY p.id DESC LIMIT 6""")
            posts = cursor.fetchall()
            return posts
def get_post_by_id(post_id):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT p.id, p.user_id, p.title, p.description, p.created_at,
                       u.username, pi.image_url, up.avatar_url
                FROM posts p
                    JOIN users u ON p.user_id = u.id
                    LEFT JOIN posts_images pi
                        ON pi.post_id = p.id AND pi.position = 1
                    LEFT JOIN users_profile up
                        ON up.user_id = p.user_id
                WHERE p.id = %s
            """, (post_id,))
            return cursor.fetchone()

