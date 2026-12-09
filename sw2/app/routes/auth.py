import datetime
import secrets
from datetime import timedelta

from flask import Blueprint, render_template, request, redirect, url_for, make_response
from werkzeug.security import generate_password_hash, check_password_hash

from DBConnection import db_connect

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["POST", "GET"])
def signup():
    if request.method == "GET":
        return render_template("base/signup.html")
    else:
        name = request.form.get("username", type=str)
        email = request.form.get("email", type=str)
        password = request.form.get("password", type=str)
        confirmation = request.form.get("confirmation", type=str)
        if not all([name, email, password, confirmation]):
            return "All forms are required", 400
        elif password != confirmation:
            return "Passwords are different", 400
        with db_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT EXISTS(SELECT 1 FROM users WHERE username = (%s) OR email = (%s))",
                               (name, email))
                user = cursor.fetchone()
                if user[0]:
                    return "User already exists", 400
                password_hash = generate_password_hash(password)
                cursor.execute("INSERT INTO users (username,email,password_hash) VALUES (%s,%s,%s)",
                               (name, email, password_hash))
                conn.commit()
                return redirect("/")


@auth_bp.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "GET":
        return render_template("base/login.html")
    else:
        identification = request.form.get("identification", type=str)
        password = request.form.get("password", type=str)
        if not all([identification, password]):
            return "All forms are required", 400
        with db_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id,username,email,password_hash FROM users WHERE ((username) = (%s) OR (email) = (%s))",
                    (identification, identification))
                user = cursor.fetchone()
                if not user or not check_password_hash(user[3], password):
                    return "Invalid login or password", 400
                session = secrets.token_urlsafe(32)
                response = make_response(redirect("/"))
                now = datetime.datetime.now()
                expires_at = now + timedelta(hours=24)
                response.set_cookie("session_id", session, httponly=True, secure=False, samesite="Lax",
                                    max_age=86400)
                cursor.execute("INSERT INTO sessions (session_id,user_id,expires_at) VALUES (%s,%s,%s)",
                               (session, user[0], expires_at))
                return response
