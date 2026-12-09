import psycopg as pc
def db_connect():
    return pc.connect("dbname=echo user=postgres password=1234 host=localhost")
