from DBConnection import get_db


def get_tag_id(cursor, tag):
    cursor.execute("""INSERT INTO tags (name)
                      VALUES (%s) ON CONFLICT(name)
            DO
    UPDATE SET name = EXCLUDED.name RETURNING id """, (tag,))
    result = cursor.fetchone()
    return result["id"]

def get_post_tags(post_id):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT t.name, t.id
                FROM posts_tags pt
                JOIN tags t ON pt.tag_id = t.id
                WHERE pt.post_id = %s
                ORDER BY t.name
            """, (post_id,))
            return cursor.fetchall()

def get_posts_by_tag(tag_name):
    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                           SELECT p.id,
                                  p.title,
                                  p.description,
                                  p.created_at,
                                  u.username,
                                  pi.image_url,
                                  up.avatar_url
                           FROM posts p
                                    JOIN users u ON p.user_id = u.id
                                    LEFT JOIN posts_images pi
                                              ON pi.post_id = p.id AND pi.position = 1
                                    LEFT JOIN users_profile up
                                              ON up.user_id = u.id
                                    JOIN posts_tags pt ON pt.post_id = p.id
                                    JOIN tags t ON t.id = pt.tag_id
                           WHERE t.name = %s
                           ORDER BY p.id DESC
                           """, (tag_name,))
            return cursor.fetchall()
