from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from services.auth_service import create_user, authenticate_user


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your email and password.", "error")
            return render_template("login.html", email=email)

        user = authenticate_user(email, password)
        if not user:
            flash("Invalid email or password.", "error")
            return render_template("login.html", email=email)

        session.clear()
        session["user_id"] = user["id"]
        session["user"] = {
            "name": user["name"],
            "email": user["email"],
            "avatar": user.get("avatar", "")
        }
        return redirect(url_for("dashboard.dashboard"))

    return render_template("login.html")


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password or not confirm_password:
            flash("Please complete all fields.", "error")
            return render_template("signup.html", name=name, email=email)

        if len(name) < 2:
            flash("Please enter your full name.", "error")
            return render_template("signup.html", name=name, email=email)

        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid email address.", "error")
            return render_template("signup.html", name=name, email=email)

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return render_template("signup.html", name=name, email=email)

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("signup.html", name=name, email=email)

        ok, error = create_user(name, email, password)
        if not ok:
            flash(error, "error")
            return render_template("signup.html", name=name, email=email)

        flash("Account created successfully. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("signup.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
