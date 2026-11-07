from flask import g, redirect, render_template, url_for


def register_routes(app):
    from . import auth
    from .admin import bp as admin
    from .student import bp as student
    from .teacher import bp as teacher

    for blueprint in (auth.bp, admin, teacher, student):
        app.register_blueprint(blueprint)

    @app.get("/")
    def index():
        if g.user:
            return redirect(url_for(f"{g.user['role']}.dashboard"))
        return render_template("index.html")
