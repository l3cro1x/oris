import os
import secrets

from cachelib import FileSystemCache
from flask import Flask, session, request, abort

from flask_session import Session

from DBConnection import init_db

sess = Session()

def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ["SECRET_KEY"]
    app.config["SESSION_TYPE"] = "cachelib"
    app.config["SESSION_CACHELIB"] = FileSystemCache(cache_dir="./flask_session")
    app.config["UPLOAD_FOLDER"] = "app/static/uploads/"
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
    sess.init_app(app)
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.posts import posts_bp
    from app.routes.comments import comments_bp
    from app.routes.users import users_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(comments_bp)

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or sent != session.get("csrf_token"):
                abort(400)

    with app.app_context():
        init_db()
    return app