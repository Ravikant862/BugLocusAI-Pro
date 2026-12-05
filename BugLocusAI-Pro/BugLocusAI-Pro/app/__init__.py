from flask import Flask, render_template, redirect, url_for, session
import os


def create_app():
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )

    # Use an environment variable in production.
    app.config["SECRET_KEY"] = os.getenv("BUGLOCUS_SECRET_KEY", "buglocus-change-this-secret-key")

    @app.route("/")
    def home():
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return render_template("index.html", user=session.get("user"))

    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.dashboard_routes import dashboard_bp
    app.register_blueprint(dashboard_bp)

    from app.routes.scan_routes import scan_bp
    app.register_blueprint(scan_bp, url_prefix="/api")

    from app.routes.fix_routes import fix_bp
    app.register_blueprint(fix_bp, url_prefix="/api")

    from app.routes.test_routes import test_bp
    app.register_blueprint(test_bp, url_prefix="/api")

    from app.routes.profile_routes import profile_bp
    app.register_blueprint(profile_bp)

    from app.routes.advanced_routes import advanced_bp
    app.register_blueprint(advanced_bp)

    from app.routes.improvement_routes import bp as improvement_bp
    app.register_blueprint(improvement_bp)

    return app
