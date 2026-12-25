from email_validator import validate_email, EmailNotValidError
from flask import Blueprint, render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash

from DBConnection import get_db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["POST", "GET"])
def signup():
    if request.method == "GET":
        return render_template("base/signup.html")
    else:
        name = request.form.get("username", type=str).strip()
        email = request.form.get("email", type=str).strip()
        password = request.form.get("password", type=str).strip()
        confirmation = request.form.get("confirmation", type=str).strip()
        if not all([name, email, password, confirmation]):
            flash("All forms are required")
            return redirect(url_for("auth.signup"))
        if len(name) >50:
            flash("Maximum length of username : 50 characters")
            return redirect(url_for("auth.signup"))
        elif password != confirmation:
            flash("Passwords are different")
            return redirect(url_for("auth.signup"))
        try:
            email_info = validate_email(email, check_deliverability=False)
            email = email_info.normalized
        except EmailNotValidError:
            flash("Invalid email address")
            return redirect(url_for("auth.signup"))
        with get_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT EXISTS(SELECT 1 FROM users WHERE username = (%s) OR email = (%s))",
                               (name, email))
                user = cursor.fetchone()
                if user["exists"]:
                    flash("User already exists")
                    return redirect(url_for("auth.signup"))
                password_hash = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO users (username,email,password_hash) VALUES (%s,%s,%s) RETURNING id,username",
                    (name, email, password_hash))
                new_user = cursor.fetchone()
                cursor.execute("INSERT INTO users_profile (user_id) VALUES (%s)", (new_user["id"],))
                conn.commit()
                session["user_id"] = new_user["id"]
                session["username"] = new_user["username"]
                return redirect("/")


@auth_bp.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "GET":
        return render_template("base/login.html")
    else:
        identification = request.form.get("identification", type=str)
        password = request.form.get("password", type=str)
        if not all([identification, password]):
            flash("All forms are required")
            return redirect(url_for("auth.login"))
        with get_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id,username,email,password_hash FROM users WHERE ((username) = (%s) OR (email) = (%s))",
                    (identification, identification))
                user = cursor.fetchone()
                if not user or not check_password_hash(user["password_hash"], password):
                    flash("Invalid login or password")
                    return redirect(url_for("auth.login"))
                session.clear()
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                return redirect("/")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")
