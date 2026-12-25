from functools import wraps

from flask import redirect, session


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args,**kwargs):
        if session.get("user_id",0):
            return view_func(*args,**kwargs)
        else:
            return redirect("/login")
    return wrapper

