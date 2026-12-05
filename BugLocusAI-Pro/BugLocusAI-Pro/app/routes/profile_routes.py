from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from services.auth_service import get_user, update_profile, change_password

profile_bp = Blueprint("profile", __name__)

def guard():
    return "user_id" not in session

@profile_bp.route("/profile", methods=["GET","POST"])
def profile():
    if guard(): return redirect(url_for("auth.login"))
    if request.method == "POST":
        ok, error = update_profile(session["user_id"], request.form.get("name",""), request.form.get("bio",""), request.form.get("avatar",""))
        if ok:
            user=get_user(session["user_id"]); session["user"]={"name":user["name"],"email":user["email"],"avatar":user.get("avatar","")}; flash("Profile updated successfully.","success")
        else: flash(error,"error")
        return redirect(url_for("profile.profile"))
    return render_template("profile.html", user=get_user(session["user_id"]))

@profile_bp.route("/profile/password", methods=["POST"])
def password():
    if guard(): return redirect(url_for("auth.login"))
    ok,error=change_password(session["user_id"], request.form.get("current_password",""), request.form.get("new_password",""))
    flash("Password changed successfully." if ok else error, "success" if ok else "error")
    return redirect(url_for("profile.profile"))
