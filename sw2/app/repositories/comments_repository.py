from DBConnection import get_db


def get_post_comments(post_id):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT c.id,
                       c.user_id,
                       u.username,
                       c.content,
                       p.avatar_url
                FROM comments c
                    JOIN users u ON c.user_id = u.id
                    LEFT JOIN users_profile p ON c.user_id = p.user_id
                WHERE c.post_id = %s
                ORDER BY c.id
            """, (post_id,))
            return cursor.fetchall()
def get_comment_by_id(comment_id):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                           SELECT c.id,c.user_id,c.content,c.post_id,u.username,p.avatar_url
                           FROM comments c
                                    JOIN users u ON c.user_id = u.id
                                    LEFT JOIN users_profile p ON c.user_id = p.user_id
                           WHERE c.id = %s
                           """, (comment_id,))

            return cursor.fetchone()