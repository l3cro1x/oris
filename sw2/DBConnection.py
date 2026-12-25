import os
import psycopg
from psycopg.rows import dict_row

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
def get_db():
    return psycopg.connect(
        dbname=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        row_factory=dict_row
    )


def init_db():
    schema_path = os.path.join(BASE_DIR, "schema.sql")

    with open(schema_path, "r", encoding="utf-8") as file:
        sql = file.read()

    with get_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql)